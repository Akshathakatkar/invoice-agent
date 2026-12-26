from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class ApprovalGate:
    draft: str
    status: str = "pending"          # pending | approved | rejected
    history: list[str] = field(default_factory=list)

    def _log(self, action: str) -> None:
        stamp = datetime.now(timezone.utc).isoformat()
        self.history.append(f"{stamp} {action}")

    def approve(self) -> None:
        self.status = "approved"
        self._log("approved")

    def reject(self) -> None:
        self.status = "rejected"
        self._log("rejected")

    def edit(self, new_draft: str) -> None:
        self.draft = new_draft
        self.status = "pending"
        self._log("edited, approval reset")

    def send(self) -> str:
        if self.status != "approved":
            raise PermissionError("Human approval required before sending.")
        self._log("sent (draft-only mode, no real email dispatched)")
        return "Email approved and queued. Draft-only mode: nothing was actually sent."