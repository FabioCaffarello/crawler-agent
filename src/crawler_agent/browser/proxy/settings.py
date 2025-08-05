from pydantic import AnyUrl, ConfigDict, Field, computed_field
from pydantic_settings import BaseSettings


class BaseProxySettings(BaseSettings):
    HOST: str = Field(..., description="Proxy host")
    PORT: int = Field(..., description="Proxy port")


class ProxySettings(BaseProxySettings):
    USER: str = Field(..., description="Proxy username")
    PASSWORD: str = Field(..., description="Proxy password")

    @computed_field
    @property
    def url(self) -> AnyUrl:
        return str(
            AnyUrl.build(
                scheme="http",
                username=self.USER,
                password=self.PASSWORD,
                host=self.HOST,
                port=self.PORT,
            )
        )


class BrightDataSettings(ProxySettings):
    model_config = ConfigDict(env_prefix="BRIGHTDATA_")


class TorSettings(BaseProxySettings):
    @computed_field
    @property
    def url(self) -> str:
        return f"socks5h://{self.HOST}:{self.PORT}"

    model_config = ConfigDict(env_prefix="TOR_")
