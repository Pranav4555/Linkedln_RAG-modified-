"""
Query Builder for RAG System - SIMPLIFIED

CRITICAL FIX: Generic keywords like "leadership" don't help retrieval
because EVERY Adam Grant post mentions them. Just use the user's
specific bullets directly.
"""

from typing import List, Dict, Any


class QueryBuilder:
    """Builds optimized queries for semantic retrieval - SIMPLIFIED."""

    def __init__(self, client_id: str = "client_001", persona_id: str = "persona_adam_grant"):
        """
        Initialize query builder.

        Args:
            client_id: Client identifier
            persona_id: Persona identifier
        """
        self.client_id = client_id
        self.persona_id = persona_id

    def build_query(self, user_bullets: List[str], persona_context: Dict = None) -> str:
        """
        Build semantic search query from user inputs - SIMPLIFIED.
        
        CRITICAL FIX: Don't add generic keywords like "leadership", "psychology".
        These appear in EVERY Adam Grant post and create noise.
        
        Instead: Use the user's specific bullets directly - they're already
        good semantic queries.

        Args:
            user_bullets: List of topic bullet points
            persona_context: Optional persona memory/context

        Returns:
            Query string for semantic search
        """
        # SIMPLIFIED: Just combine the bullets
        # User's bullets are already specific and semantic
        query = " ".join(user_bullets)
        
        # Optional: Add ONE main theme if it helps disambiguation
        # But only if the bullets are very short/vague
        if persona_context and len(query.split()) < 5:
            main_theme = persona_context.get('recurring_themes', [''])[0]
            if main_theme:
                query = f"{query} {main_theme}"
        
        return query.strip()

    def get_query_metadata(self, query: str, user_bullets: List[str]) -> Dict[str, Any]:
        """
        Get metadata about query construction for transparency.

        Args:
            query: Built query string
            user_bullets: Original user inputs

        Returns:
            Metadata dictionary
        """
        return {
            "query": query,
            "user_bullets": user_bullets,
            "query_length": len(query.split()),
            "persona_used": self.persona_id,
            "construction_method": "direct_bullets"
        }