"""Module to handle endpoint responses"""

from asyncio import to_thread

from fastapi import APIRouter, HTTPException, Request, status
from fastapi_cache.decorator import cache

from ms_active_directory import ADDomain

from aind_active_directory_service_server.models import HealthCheck, UserInfo
from aind_active_directory_service_server.configs import settings

router = APIRouter()


# Seconds to wait for a response from a domain controller. The metadata
# service waits up to 10 seconds for a lookup, so give up before then.
LDAP_RECEIVE_TIMEOUT = 8


def find_ad_user(domain: ADDomain, username: str):
    """Look up a user in Active Directory, or None if not found. The
    ms_active_directory calls block on LDAP, so run this in a thread to keep
    the event loop free.

    Params:
        domain (ADDomain): the domain shared by all requests, created in the
            app lifespan
        username (str): user login or full name

    Returns:
        ADUser | None: the user with its mail attribute
    """
    ad_session = domain.create_session_as_user(
        settings.username,
        settings.password.get_secret_value(),
        receive_timeout=LDAP_RECEIVE_TIMEOUT,
    )
    try:
        return ad_session.find_user_by_name(
            username, attributes_to_lookup=["mail"]
        )
    finally:
        ad_session.get_ldap_connection().unbind()


@router.get(
    "/healthcheck",
    tags=["healthcheck"],
    summary="Perform a Health Check",
    response_description="Return HTTP Status Code 200 (OK)",
    status_code=status.HTTP_200_OK,
    response_model=HealthCheck,
    operation_id="get_health",
)
async def get_health() -> HealthCheck:
    """
    ## Endpoint to perform a healthcheck on.

    Returns:
        HealthCheck: Returns a JSON response with the health status
    """
    return HealthCheck()


@router.get(
    "/user_info/{username}",
    response_model=UserInfo,
    operation_id="get_user_from_active_directory",
)
@cache(expire=86400)
async def get_user_from_active_directory(
    request: Request, username: str
) -> UserInfo:
    """Queries active directory for user information

    Params:
        username (str): user login or full name

    Returns:
        UserInfo: user information from Active Directory
    """
    ad_user = await to_thread(
        find_ad_user, request.app.state.ad_domain, username
    )
    if ad_user is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"User {username} not found in the institute Active Directory"
            ),
        )
    return UserInfo(
        username=ad_user.samaccount_name,
        full_name=ad_user.common_name,
        email=ad_user.all_attributes["mail"],
    )
