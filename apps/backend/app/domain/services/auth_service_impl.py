# import logging
# from uuid import UUID

# from fastapi import HTTPException, Request
# from fastapi_sessions.backends.implementations import InMemoryBackend
# from fastapi_sessions.frontends.implementations import CookieParameters, SessionCookie
# from fastapi_sessions.session_verifier import SessionVerifier

# from app.domain.models.user_models import DomainAuthModel

# logger = logging.getLogger(__name__)

# # Use more secure cookie parameters
# cookie_params = CookieParameters(
#     # Set to True in production
#     secure=False,
#     # Prevents JavaScript access
#     httponly=True,
#     # Helps against CSRF
#     samesite="lax",
#     # Set a reasonable max_age for cookies (2 hours)
#     max_age=7200,
# )

# # Uses UUID
# cookie = SessionCookie(
#     cookie_name="app_session",
#     identifier="app_auth",
#     auto_error=True,
#     secret_key="CHANGE_ME_IN_PRODUCTION",  # ⚠️ Change this in production!
#     cookie_params=cookie_params,
# )

# # In-memory backend for sessions
# backend = InMemoryBackend[UUID, DomainAuthModel]()


# class DomainAuthServiceImpl(SessionVerifier[UUID, DomainAuthModel]):
#     def __init__(
#         self,
#         *,
#         identifier: str,
#         auto_error: bool,
#         backend: InMemoryBackend[UUID, DomainAuthModel],
#         auth_http_exception: HTTPException,
#     ):
#         self._identifier = identifier
#         self._auto_error = auto_error
#         self._backend = backend
#         self._auth_http_exception = auth_http_exception

#     @property
#     def identifier(self):
#         return self._identifier

#     @property
#     def backend(self):
#         return self._backend

#     @property
#     def auto_error(self):
#         return self._auto_error

#     @property
#     def auth_http_exception(self):
#         return self._auth_http_exception

#     def verify_session(self, auth_model: DomainAuthModel) -> bool:
#         """If the session exists, it is valid"""
#         # You can add additional validation logic here if needed
#         return True

#     # Helper method to extract session ID from request
#     def extract_session_id(self, request: Request) -> UUID:
#         try:
#             cookie_value = request.cookies.get(cookie.cookie_name)
#             if not cookie_value:
#                 logger.error("No session cookie found in request")
#                 raise self.auth_http_exception

#             session_id = cookie._verifier.extract_id_from_cookie_value(cookie_value)
#             return session_id
#         except Exception as e:
#             logger.error(f"Failed to extract session ID: {e}")
#             raise self.auth_http_exception


# verifier = DomainAuthServiceImpl(
#     identifier="app-project_auth",
#     auto_error=True,
#     backend=backend,
#     auth_http_exception=HTTPException(
#         status_code=401,
#         detail="Invalid or expired session",
#         headers={"WWW-Authenticate": "Bearer"},
#     ),
# )
