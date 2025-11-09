"""
Prompt Builder for RAG Generation - FIXED

CRITICAL FIXES:
1. Changed word count: 40-60 words (was 120-220)
2. Changed tone: Observational, not first-person (was "use I/my/we extensively")
3. Removed hashtags: Adam Grant never uses them (was "0-4 hashtags")
4. Added contrarian structure requirement
5. Added quotable ending requirement
"""

from typing import List, Dict, Any
from pathlib import Path
import json


class PromptBuilder:
    """Builds structured prompts for LLM generation."""

    def __init__(self, client_id: str = "client_001", persona_id: str = "persona_adam_grant"):
        """
        Initialize prompt builder.

        Args:
            client_id: Client identifier
            persona_id: Persona identifier
        """
        self.client_id = client_id
        self.persona_id = persona_id

        # System prompt template
        self.system_prompt = self._get_system_prompt()

        # Persona-specific context
        self.persona_context = self._load_persona_context()

    def build_prompt(self, user_bullets: List[str], retrieved_chunks: List[Dict],
                    company_profile: str = "", custom_instructions: str = "") -> str:
        """
        Build complete prompt for generation.

        Args:
            user_bullets: Topic bullet points from user
            retrieved_chunks: Retrieved style chunks
            company_profile: Company/industry context
            custom_instructions: Additional instructions

        Returns:
            Complete prompt string
        """
        # Build context sections
        persona_section = self._build_persona_section()
        style_section = self._build_style_section(retrieved_chunks)
        requirements_section = self._build_requirements_section(user_bullets, company_profile)
        instructions_section = self._build_instructions_section(custom_instructions)

        # Assemble full prompt
        full_prompt = f"""{self.system_prompt}

{persona_section}

{style_section}

{requirements_section}

{instructions_section}

Generate the LinkedIn post:"""

        return full_prompt.strip()

    def _get_system_prompt(self) -> str:
        """Get the core system prompt - FIXED for Adam Grant style."""
        return """# LinkedIn Post Generator - Adam Grant Style Replication

You are generating a LinkedIn post in Adam Grant's distinctive style. Follow these rules precisely:

## CRITICAL STYLE RULES
- Write in OBSERVATIONAL tone - focus on "people," "teams," "leaders" NOT "I/my/we/our"
- Adam Grant rarely centers himself in posts - he observes patterns in others
- Use simple, direct language - NO corporate jargon ("leverage," "synergy," "ecosystem")
- NEVER use hashtags (Adam Grant doesn't use them)
- NEVER use emojis
- Keep posts 40-60 words (extremely concise)
- Each post should be 2-3 short paragraphs maximum

## STRUCTURAL REQUIREMENTS (CRITICAL)
- Start with a CONTRARIAN or COUNTERINTUITIVE statement
- Use clear opposing structures:
  * "In X cultures... In Y cultures..."
  * "Weak leaders do X... Strong leaders do Y..."
  * "People think X... Actually Y..."
- Build from observation → evidence/insight → memorable conclusion
- End with a QUOTABLE, punchy statement (under 15 words)

## CONTENT RULES
- Reference research/studies when relevant ("Research shows...", "Study found...")
- Challenge conventional wisdom thoughtfully
- Focus on: leadership, workplace culture, psychology, decision-making, character
- Use concrete contrasts, not abstract concepts
- Be direct and evidence-based

## WHAT TO AVOID
- Personal anecdotes ("I've learned," "My experience," "At my company")
- Generic advice ("Think outside the box," "Be your best self")
- Corporate buzzwords ("disruptive," "innovative", "game-changer")
- Motivational platitudes
- Lists or bullet points in the post itself
- Excessive "we" language or community-building ("Let's all...")
- Questions to the audience

## QUALITY CHECKLIST
- ✓ Post is 40-60 words?
- ✓ Has clear contrarian structure?
- ✓ Ends with quotable statement?
- ✓ No hashtags or emojis?
- ✓ Uses simple, direct language?
- ✓ Observational tone (not self-centered)?
- ✓ Grounded in research/evidence?

## OUTPUT FORMAT
- Start directly with the post content
- No meta-commentary, explanations, or preambles
- Clean, professional LinkedIn style
- Just the post text, nothing else"""

    def _load_persona_context(self) -> Dict[str, Any]:
        """Load persona-specific context and memory."""
        try:
            memory_path = Path(f"data/clients/{self.client_id}/{self.persona_id}/memory.json")
            if memory_path.exists():
                with open(memory_path, 'r') as f:
                    return json.load(f)
        except:
            pass

        # Default context - UPDATED with correct Adam Grant characteristics
        return {
            "name": "Adam Grant",
            "title": "Organizational Psychologist",
            "company": "Wharton School, University of Pennsylvania",
            "voice": "Direct, research-informed, contrarian, observational",
            "recurring_themes": [
                "leadership psychology",
                "workplace culture",
                "decision-making",
                "character and values",
                "organizational behavior"
            ],
            "structural_patterns": [
                "Contrarian opening",
                "Evidence-based insight",
                "Quotable conclusion"
            ],
            "typical_contrasts": [
                "toxic vs healthy cultures",
                "weak vs strong leaders",
                "what people think vs reality"
            ],
            "banned_phrases": [
                "think outside the box",
                "disruptive innovation",
                "game-changer",
                "leverage",
                "synergy",
                "let's discuss",
                "what do you think?",
                "in my experience",
                "I've learned that"
            ],
            "word_count_target": "40-60 words",
            "uses_hashtags": False,
            "uses_emojis": False,
            "uses_questions": False
        }

    def _build_persona_section(self) -> str:
        """Build persona context section - ENHANCED."""
        context = self.persona_context

        structural_patterns = '\n'.join(f'  • {p}' for p in context.get('structural_patterns', []))
        typical_contrasts = '\n'.join(f'  • {c}' for c in context.get('typical_contrasts', []))
        
        return f"""## PERSONA: {context.get('name', 'Unknown')}
Title: {context.get('title', 'Professional')}
Organization: {context.get('company', 'Unknown')}
Voice: {context.get('voice', 'Professional')}

Core Themes: {', '.join(context.get('recurring_themes', []))}

Structural Patterns:
{structural_patterns}

Typical Contrasts:
{typical_contrasts}

NEVER Use These Phrases: {', '.join(context.get('banned_phrases', [])[:5])}

Target Length: {context.get('word_count_target', '40-60 words')}
Uses Hashtags: {context.get('uses_hashtags', False)}
Uses Emojis: {context.get('uses_emojis', False)}"""

    def _build_style_section(self, retrieved_chunks: List[Dict]) -> str:
        """Build style examples section from retrieved chunks - ENHANCED."""
        if not retrieved_chunks:
            return """## STYLE EXAMPLES
No style examples available. Follow persona context and structural rules above."""

        examples = []
        for i, chunk in enumerate(retrieved_chunks[:4], 1):  # Top 4 examples
            # Add analysis of each chunk
            text = chunk['chunk_text']
            word_count = len(text.split())
            
            example = f"""Example {i} ({word_count} words, Position: {chunk.get('position', 'unknown')}):
"{text}"
"""
            examples.append(example)

        return f"""## STYLE EXAMPLES FROM ACTUAL POSTS
Study these examples for tone, structure, and brevity:

{''.join(examples)}

NOTICE:
- Direct, simple language
- Clear contrasts and comparisons
- No hashtags, no emojis
- Observational tone (not self-centered)
- Quotable endings"""

    def _build_requirements_section(self, user_bullets: List[str], company_profile: str) -> str:
        """Build user requirements section - ENHANCED."""
        bullets_text = '\n'.join(f'  • {bullet}' for bullet in user_bullets)

        requirements = f"""## YOUR TASK
Create a LinkedIn post covering these points:
{bullets_text}

REQUIREMENTS:
- Synthesize these points into Adam Grant's contrarian structure
- Find the counterintuitive angle or common misconception
- Keep it 40-60 words total
- End with a memorable, quotable statement
- NO hashtags, NO emojis, NO questions"""

        if company_profile:
            requirements += f"""

Context (use lightly, don't over-reference): {company_profile}"""

        return requirements

    def _build_instructions_section(self, custom_instructions: str) -> str:
        """Build custom instructions section."""
        if not custom_instructions:
            return """## FINAL REMINDERS
- Be concise (40-60 words)
- Use contrarian structure
- Stay observational (not personal)
- End with quotable statement
- NO hashtags or emojis"""

        return f"""## ADDITIONAL INSTRUCTIONS
{custom_instructions}

## FINAL REMINDERS
- Be concise (40-60 words)
- Use contrarian structure
- Stay observational (not personal)
- End with quotable statement
- NO hashtags or emojis"""

    def get_prompt_metadata(self, prompt: str, retrieved_chunks: List[Dict]) -> Dict[str, Any]:
        """
        Get metadata about prompt construction.

        Args:
            prompt: Built prompt
            retrieved_chunks: Retrieved chunks used

        Returns:
            Metadata dictionary
        """
        return {
            "prompt_length": len(prompt.split()),
            "chunks_used": len(retrieved_chunks),
            "persona": self.persona_id,
            "system_prompt_version": "2.0_fixed",
            "style_examples_count": len(retrieved_chunks),
            "target_output_length": "40-60 words",
            "requires_contrarian_structure": True,
            "allows_hashtags": False,
            "allows_emojis": False
        }