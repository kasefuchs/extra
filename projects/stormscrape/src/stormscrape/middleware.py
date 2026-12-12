import asyncio
from http.cookies import SimpleCookie

from aiohttp import ClientHandlerType, ClientRequest, ClientResponse

from .cookie import ChallengeCookie
from .util import fixed_encode_uri_component

CHALLENGE_COOKIE = "__js_p_"
CHALLENGE_HASH_COOKIE = "__jhash_"
USER_AGENT_COOKIE = "__jua_"
USER_AGENT_HEADER = "User-Agent"
CHALLENGE_DELAY = 1.0


class ChallengeMiddleware:
    @staticmethod
    async def __call__(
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

        challenge = ChallengeCookie.parse(raw_cookie.value)

        jar = request.session.cookie_jar
        jar.update_cookies(preflight.cookies, preflight.url)
        result = ChallengeMiddleware.make_cookies(challenge, user_agent)
        jar.update_cookies(result, request.url)

        request.update_cookies(jar.filter_cookies(request.url))

        return await handler(request)

    @staticmethod
    def make_cookies(challenge: ChallengeCookie, user_agent: str) -> SimpleCookie:
        result = SimpleCookie()

        for name, value in (
            (CHALLENGE_HASH_COOKIE, str(challenge.computed)),
            (USER_AGENT_COOKIE, fixed_encode_uri_component(user_agent)),
        ):
            result[name] = value
            result[name]["path"] = "/"
            result[name]["max-age"] = str(challenge.age)

            if challenge.sec:
                result[name]["secure"] = True
                result[name]["samesite"] = "None"

        return result
