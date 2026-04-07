from typing import Any

import requests
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class DifyPluginsAicubAigcProvider(ToolProvider):
    
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            api_key = credentials.get("api_key")
            if not api_key:
                raise ToolProviderCredentialValidationError("AICUB API key is required")
            if len(api_key) < 10:
                raise ToolProviderCredentialValidationError("AICUB API key length is invalid")
            self._test_tongyi_connection(api_key)
        except Exception as e:
            raise ToolProviderCredentialValidationError(
                f"AICUB API credential validation failed: {str(e)}"
            )

    def _test_tongyi_connection(self, api_key: str) -> None:
        url = "https://aiclub.zimaocloud.com/model/openApi/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }
        payload = {
            "model": "glm-5",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello"},
            ],
            "max_tokens": 8,
        }

        # 调试信息 - 可以临时取消注释来查看请求详情
        # print(f"Debug - URL: {url}")
        # print(f"Debug - Headers: {headers}")
        # print(f"Debug - Payload: {payload}")

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
        except requests.RequestException as req_err:
            raise ToolProviderCredentialValidationError(
                f"Unable to reach Tongyi service: {req_err}"
            )

        if response.status_code != 200:
            try:
                data = response.json()
                error_message = (
                        data.get("error", {}).get("message")
                        or data.get("message")
                        or response.text
                )
            except Exception:
                error_message = response.text
            raise ToolProviderCredentialValidationError(
                f"Tongyi API error {response.status_code}: {error_message}"
            )

        try:
            data = response.json()
        except ValueError:
            raise ToolProviderCredentialValidationError(
                "Tongyi API returned non-JSON response"
            )

        choices = data.get("choices")
        if not isinstance(choices, list) or len(choices) == 0:
            raise ToolProviderCredentialValidationError(
                "Tongyi API response missing valid choices"
            )
    #########################################################################################
    # If OAuth is supported, uncomment the following functions.
    # Warning: please make sure that the sdk version is 0.4.2 or higher.
    #########################################################################################
    # def _oauth_get_authorization_url(self, redirect_uri: str, system_credentials: Mapping[str, Any]) -> str:
    #     """
    #     Generate the authorization URL for dify-plugins-aicub-aigc OAuth.
    #     """
    #     try:
    #         """
    #         IMPLEMENT YOUR AUTHORIZATION URL GENERATION HERE
    #         """
    #     except Exception as e:
    #         raise ToolProviderOAuthError(str(e))
    #     return ""
        
    # def _oauth_get_credentials(
    #     self, redirect_uri: str, system_credentials: Mapping[str, Any], request: Request
    # ) -> Mapping[str, Any]:
    #     """
    #     Exchange code for access_token.
    #     """
    #     try:
    #         """
    #         IMPLEMENT YOUR CREDENTIALS EXCHANGE HERE
    #         """
    #     except Exception as e:
    #         raise ToolProviderOAuthError(str(e))
    #     return dict()

    # def _oauth_refresh_credentials(
    #     self, redirect_uri: str, system_credentials: Mapping[str, Any], credentials: Mapping[str, Any]
    # ) -> OAuthCredentials:
    #     """
    #     Refresh the credentials
    #     """
    #     return OAuthCredentials(credentials=credentials, expires_at=-1)
