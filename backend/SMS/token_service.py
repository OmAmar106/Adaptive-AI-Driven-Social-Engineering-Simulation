import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from backend.SMS.models import SMSInvitation
INVITATION_EXPIRY_HOURS = 24

def hash_invitation_token(token: str) -> str:
    """Return the SHA-256 hash of an invitation token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def create_invitation(
    db: Session,
    result_id: str,
) -> str:
    """
    Create or rotate an employee's SMS invitation. Only the token hash is stored in the database. Returns the raw token for delivery to the employee.
    """
    now = datetime.now(timezone.utc)
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_invitation_token(raw_token)
    invitation = db.scalar(
        select(SMSInvitation).where(
            SMSInvitation.result_id == result_id
        )
    )
    if invitation is None:
        invitation = SMSInvitation(
            result_id=result_id,
            token_hash=token_hash,
            expires_at=now + timedelta(
                hours=INVITATION_EXPIRY_HOURS
            ),
        )
        db.add(invitation)
    else:
        invitation.token_hash = token_hash
        invitation.expires_at = now + timedelta(
            hours=INVITATION_EXPIRY_HOURS
        )
        invitation.consumed_at = None
        invitation.revoked_at = None
    db.flush()
    return raw_token

def consume_invitation(
    db: Session,
    raw_token: str,
) -> str | None:
    """
    Atomically consume a valid invitation. Returns the associated result_id on success. Returns None for invalid, expired, revoked, or previously consumed invitations.
    """
    if not raw_token:
        return None
    now = datetime.now(timezone.utc)
    token_hash = hash_invitation_token(raw_token)
    invitation = db.scalar(
        select(SMSInvitation.result_id).where(
            SMSInvitation.token_hash == token_hash
        )
    )
    if invitation is None:
        return None
    result = db.execute(
        update(SMSInvitation)
        .where(
            SMSInvitation.token_hash == token_hash,
            SMSInvitation.consumed_at.is_(None),
            SMSInvitation.revoked_at.is_(None),
            SMSInvitation.expires_at > now,
        )
        .values(consumed_at=now)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        return None
    db.flush()
    return invitation