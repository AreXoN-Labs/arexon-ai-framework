import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_bp05_mvp import fixture

from arexon.cli import result_for
from arexon.cli.verification import VerificationCLIHost
from arexon.cli.workflow import WorkflowHost
from arexon.contracts.validation import ContractError, canonical, identity
from arexon.policies.admission import TrustedAdmissionHost, intent_key
from arexon.readers.pages import TranscriptVerifier
from arexon.verification import TaskGate


class OfflineGateSliceTests(unittest.TestCase):
    def test_exact_pages_and_current_review_qualify_the_local_fixture(self):
        setup, packet, sources = fixture()
        baseline = packet["task"]
        current = dict(baseline, state="OBSERVED", revision=2)
        source, sidecar = packet["subjects"]
        packet["acceptance"]["checks"][0]["expected_digest"] = source["digest"]
        sidecar.update(digest=identity(packet["acceptance"]),
                       byte_length=len(canonical(packet["acceptance"])))
        coverage = None
        op = object()

        with TemporaryDirectory() as work:
            root = Path(work)
            for record_id, raw in sources.items():
                (root / record_id).write_bytes(raw)
            path = root / baseline["acceptance_artifact_id"]
            path.write_bytes(canonical(packet["acceptance"]))
            gate = TaskGate(
                baseline, packet["acceptance"], packet["subjects"], contracts=setup["contracts"],
                read_subject=lambda record: (
                    1, (root / record["record_id"]).read_bytes()
                ),
                observe_instructions=lambda task: coverage,
                verify_review=lambda ticket, intent: admission.check_approval(ticket, intent),
                author_id=baseline["owner"]["actor_id"],
                actor_id="local-operator", config_digest=identity("configuration"),
                policy_digest=identity("policy"),
            )

            host = WorkflowHost(setup["contracts"], sources, project_id=baseline["project_id"])
            prepared, _ = host.run(["context", "plan", "--input", "-"],
                                   io.BytesIO(canonical(packet)))
            self.assertEqual(prepared["exit_code"], 0)
            meta = host.client_metadata()
            plan = meta["plan_digest"]
            scope = meta["scope_key"]
            delivery = host.client_packet(expected_plan=plan, current_scope=scope)
            self.assertEqual(gate.evaluate(current)["reason"], "INSTRUCTIONS_UNOBSERVED")

            sinks = {
                source["source_id"]: TranscriptVerifier(
                    source["manifest"], expected_plan=identity(source["manifest"]),
                    expected_scope=scope, current_scope=scope,
                )
                for source in meta["sources"]
            }
            received = {key: bytearray() for key in sinks}
            for frame in delivery.iter_pages(expected_plan=plan, current_scope=scope):
                source = frame["source_id"]
                sinks[source].accept(frame, current_scope=scope)
                received[source].extend(frame["text"].encode())
            for source, sink in sinks.items():
                sink.finish(current_scope=scope)
                self.assertEqual(bytes(received[source]), sources[source])
            coverage = identity({key: value.decode() for key, value in received.items()})

            intent = gate.review_intent(current)
            admission = TrustedAdmissionHost(
                project_id=intent["project_id"], actor_id=intent["actor_id"],
                config_digest=intent["config_digest"], policy_digest=intent["policy_digest"],
                issuer=op, host_ceiling=[intent_key(intent)],
            )
            review = admission.approve(intent, issuer=op, human_identity="another-operator",
                                       assurance="OPERATOR_ATTESTED")
            verdict = gate.evaluate(current, review=review)
            self.assertEqual(verdict["status"], "ELIGIBLE")
            self.assertEqual(list(verdict["checks"].values()), ["PASS"])
            verification = VerificationCLIHost(lambda _: (current, gate, review))
            args = ["verify", "evaluate", "--task", baseline["record_id"]]
            response, summary = result_for(args, None, verification_host=verification)
            self.assertEqual(response["outcome"], "OK")
            self.assertIn(verdict["evidence_digest"], summary)

            path.write_bytes(b"Changed acceptance file")
            with self.assertRaises(ContractError) as changed:
                gate.evaluate(current, review=review)
            self.assertEqual(changed.exception.code, "DRIFT")
