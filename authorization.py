
def can_access_record(user_id, record_owner_id):
    if not isinstance(user_id, str):
        return False

    if not isinstance(record_owner_id, str):
        return False

    if not user_id or not record_owner_id:
        return False

    return user_id == record_owner_id


def authorize_agent_request(session, agent_request, record_owner_id):
    if not isinstance(session, dict):
        return False

    authenticated_user = session.get("authenticated_user")

    if not isinstance(authenticated_user, str):
        return False

    return can_access_record(
        authenticated_user,
        record_owner_id
    )
