from app.logger import get_logger

logger = get_logger(__name__)

class ResponseValidator:
    """
    Validates the LLM's output to catch obvious hallucinations or rule-breaking
    before presenting it to the user.
    """
    @staticmethod
    def validate(response: str, context_provided: bool) -> str:
        logger.info("Validating LLM response against constraints...")
        
        response_lower = response.lower()
        
        # Rule 1: If no context was provided, the LLM should admit it doesn't know.
        # If it confidently answered anyway, it hallucinated.
        if not context_provided:
            safe_phrases = ["do not have enough information", "not enough information", "cannot answer"]
            if not any(phrase in response_lower for phrase in safe_phrases):
                logger.warning("Validation failed: LLM hallucinated an answer without context.")
                return "The system could not find enough evidence in the provided documents to answer this question reliably."
                
        # Rule 2: Basic check for citations
        # If context was provided and it didn't say "source" or "page" or use brackets, warn.
        if context_provided and "source" not in response_lower and "page" not in response_lower and "[" not in response:
            logger.warning("Validation warning: The LLM may have failed to include proper citations.")
            # We don't overwrite the response here, just log the warning for auditing.

        logger.info("Response passed validation checks.")
        return response
