import asyncio

from aiohttp import ClientHandlerType, ClientRequest, ClientResponse

from .util import challenge_hash, fixed_encode_uri_component

CHALLENGE_COOKIE = "__js_p_"
CHALLENGE_HASH_COOKIE = "__jhash_"
USER_AGENT_COOKIE = "__jua_"
USER_AGENT_HEADER = "User-Agent"
CHALLENGE_DELAY = 1.0


async def challenge_middleware(
    request: ClientRequest,
    handler: ClientHandlerType,
) -> ClientResponse:
    preflight = await handler(request)
    user_agent = request.headers.get(USER_AGENT_HEADER, "")
    raw_cookie = preflight.cookies.get(CHALLENGE_COOKIE)
    if not raw_cookie:
        return preflight

    await preflight.read()
    preflight.release()

    await asyncio.sleep(CHALLENGE_DELAY)

    jar = request.session.cookie_jar
    jar.update_cookies(preflight.cookies, preflight.url)
    jar.update_cookies(
        {
            CHALLENGE_HASH_COOKIE: str(challenge_hash(raw_cookie.value)),
            USER_AGENT_COOKIE: fixed_encode_uri_component(user_agent),
        },
        request.url,
    )

    request.update_cookies(jar.filter_cookies(request.url))

    return await handler(request)
