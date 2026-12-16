from .LLMENUMS import LLMENUMS
from .providers.Cohereprovider import cohereprovider
from .providers.openaiprovider import openaiprovider    

class LLMFactory:
    def __init__(self, config:dict):
        self.config=config

    def create(self, provider: str, api_key: str | None = None, apiurl: str = None, default_output_max: int = 1000, default_input_max: int = 1000, default_generation_temprature: float = 0.1):
        if provider==LLMENUMS.OPENAI:
        
            return openaiprovider(api_key=self.config.OPENAI_API_KEY, apiurl=self.config.OPENAI_API_URL, default_output_max=self.config.GENERATION_DEFAULT_MAX_OUTPUT_TOKENS, default_input_max=self.config.INPUT_DEFAULT_MAX_CHARACTERS, default_generation_temprature=self.config.GENERATION_DEFAULT_TEMPRATURE)
        elif provider==LLMENUMS.COHERE:
            return cohereprovider(api_key=self.config.COHERE_API_KEY, default_output_max=self.config.GENERATION_DEFAULT_MAX_OUTPUT_TOKENS, default_input_max=self.config.INPUT_DEFAULT_MAX_CHARACTERS, default_generation_temprature=self.config.GENERATION_DEFAULT_TEMPRATURE)
        else:
            raise ValueError(f"Invalid provider: {provider}. Supported providers are: {list(LLMENUMS.__dict__.keys())}")