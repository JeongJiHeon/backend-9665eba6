"""AI agent service for parsing natural language event descriptions."""

import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import openai
from openai import AsyncOpenAI

from app.core.config import settings
from app.schemas.event import AIParseResponse
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AIAgentService:
    """AI agent for parsing natural language event descriptions."""
    
    def __init__(self):
        """Initialize AI agent service."""
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    async def parse_natural_language(
        self,
        text: str,
        user_timezone: str = "Asia/Seoul"
    ) -> AIParseResponse:
        """Parse natural language event description.
        
        Args:
            text: Natural language event description
            user_timezone: User's timezone (default: Asia/Seoul)
            
        Returns:
            Parsed event data
            
        Raises:
            ValueError: If parsing fails
        """
        logger.info(
            "parsing_natural_language",
            text=text,
            timezone=user_timezone
        )
        
        try:
            # Create prompt for GPT
            system_prompt = self._create_system_prompt(user_timezone)
            user_prompt = self._create_user_prompt(text)
            
            # Call OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Empty response from AI")
            
            parsed_data = json.loads(content)
            
            # Validate and create response
            result = self._validate_parsed_data(parsed_data)
            
            logger.info(
                "parsed_successfully",
                title=result.title,
                confidence=result.confidence
            )
            
            return result
            
        except openai.OpenAIError as e:
            logger.error("openai_error", error=str(e))
            raise ValueError(f"AI parsing failed: {str(e)}")
        except json.JSONDecodeError as e:
            logger.error("json_decode_error", error=str(e))
            raise ValueError(f"Failed to parse AI response: {str(e)}")
        except Exception as e:
            logger.error("unexpected_error", error=str(e))
            raise ValueError(f"Unexpected error during parsing: {str(e)}")
    
    def _create_system_prompt(self, timezone: str) -> str:
        """Create system prompt for AI.
        
        Args:
            timezone: User's timezone
            
        Returns:
            System prompt
        """
        current_time = datetime.now().isoformat()
        
        return f"""You are an intelligent calendar event parser. Your task is to parse natural language descriptions of events into structured data.

Current time: {current_time}
Timezone: {timezone}

Parse the user's input and extract:
1. title: A clear, concise event title (required)
2. description: Additional details about the event (optional)
3. start_time: Event start time in ISO 8601 format (required)
4. end_time: Event end time in ISO 8601 format (required)
5. location: Event location if mentioned (optional)
6. confidence: Your confidence in the parsing (0.0 to 1.0)

Rules:
- If no specific date is mentioned, assume it's for the nearest future occurrence
- If only time is mentioned, assume it's for today if the time hasn't passed, otherwise tomorrow
- "내일" (tomorrow), "다음주" (next week), "다음달" (next month) should be calculated from current time
- If no duration is specified, default to 1 hour
- If end time is before start time, assume it's the next day
- For Korean input: understand common Korean date/time expressions
- Return valid ISO 8601 datetime strings with timezone

Return ONLY valid JSON with these exact fields: title, description, start_time, end_time, location, confidence

Example input: "내일 오후 3시에 팀 미팅"
Example output:
{{
  "title": "팀 미팅",
  "description": null,
  "start_time": "2024-01-16T15:00:00+09:00",
  "end_time": "2024-01-16T16:00:00+09:00",
  "location": null,
  "confidence": 0.95
}}"""
    
    def _create_user_prompt(self, text: str) -> str:
        """Create user prompt.
        
        Args:
            text: User's natural language input
            
        Returns:
            User prompt
        """
        return f"Parse this event description: {text}"
    
    def _validate_parsed_data(self, data: Dict[str, Any]) -> AIParseResponse:
        """Validate parsed data and create response.
        
        Args:
            data: Parsed data from AI
            
        Returns:
            Validated AI parse response
            
        Raises:
            ValueError: If validation fails
        """
        required_fields = ["title", "start_time", "end_time", "confidence"]
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            raise ValueError(f"Missing required fields: {missing_fields}")
        
        # Parse datetime strings
        try:
            start_time = datetime.fromisoformat(data["start_time"].replace('Z', '+00:00'))
            end_time = datetime.fromisoformat(data["end_time"].replace('Z', '+00:00'))
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Invalid datetime format: {str(e)}")
        
        # Validate times
        if end_time <= start_time:
            raise ValueError("End time must be after start time")
        
        # Validate confidence
        confidence = float(data["confidence"])
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        
        return AIParseResponse(
            title=data["title"],
            description=data.get("description"),
            start_time=start_time,
            end_time=end_time,
            location=data.get("location"),
            confidence=confidence
        )
