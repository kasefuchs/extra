import asyncio

from aiohttp import ClientHandlerType, ClientRequest, ClientResponse

from .cookie import ChallengeCookie
from .util import fixed_encode_uri_component

CHALLENGE_COOKIE = "__js_p_"
HASH_COOKIE = "__jhash_"
USER_AGENT_COOKIE = "__jua_"

CHALLENGE_DELAY = 1.0


class ChallengeMiddleware:
    async def __call__(
        self,
        request: ClientRequest,
        handler: ClientHandlerType,
    ) -> ClientResponse:
        preflight = await handler(request)
        if not CHALLENGE_COOKIE in preflight.cookies:
            return preflight

        raw_cookie = preflight.cookies[CHALLENGE_COOKIE]

        await preflight.read()
        preflight.release()

        cookie = ChallengeCookie.parse(raw_cookie.value)

        await asyncio.sleep(CHALLENGE_DELAY)

        jar = request.session.cookie_jar
        jar.update_cookies(preflight.cookies, preflight.url)
        jar.update_cookies(
            {
                HASH_COOKIE: str(cookie.compute),
                USER_AGENT_COOKIE: fixed_encode_uri_component(request.headers.get("User-Agent", "")),
            },
            request.url,
        )

        request.update_cookies(jar.filter_cookies(request.url))

        return await handler(request)
