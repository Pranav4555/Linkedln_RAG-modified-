"""
Post-Generation Checks - FIXED

CRITICAL FIXES:
1. Word count: 40-70 words (was 120-220)
2. Hashtags: 0 allowed (was 0-4)
3. First-person: Check for EXCESSIVE use, not require it (was require it)
4. Add contrarian structure check
"""

import re
from typing import Dict, List, Any
from difflib import SequenceMatcher


class PostChecker:
    """Validates generated LinkedIn posts."""

    def __init__(self):
        """Initialize checker with validation rules - FIXED for Adam Grant."""
        # FIXED: Adam Grant's actual metrics
        self.min_words = 40
        self.max_words = 70  # Allow slight buffer
        self.max_hashtags = 0  # Adam Grant NEVER uses hashtags

        # Banned elements
        self.banned_phrases = [
            "think outside the box",
            "disruptive innovation",
            "game-changing",
            "revolutionary",
            "cutting-edge",
            "next-level",
            "world-class",
            "best in class",
            "industry-leading",
            "leverage",
            "synergy",
            "ecosystem"
        ]

    def check_post(self, post_text: str, retrieved_chunks: List[Dict] = None) -> Dict[str, Any]:
        """
        Run all validation checks on a generated post.

        Args:
            post_text: Generated post text
            retrieved_chunks: Retrieved chunks for plagiarism check

        Returns:
            Validation results dictionary
        """
        results = {
            "overall_pass": True,
            "checks": {},
            "issues": [],
            "suggestions": []
        }

        # Run individual checks
        checks = [
            ("word_count", self._check_word_count(post_text)),
            ("tone", self._check_tone(post_text)),
            ("hashtags", self._check_hashtags(post_text)),
            ("emojis", self._check_emojis(post_text)),
            ("banned_phrases", self._check_banned_phrases(post_text)),
            ("structure", self._check_structure(post_text)),
        ]

        if retrieved_chunks:
            checks.append(("plagiarism", self._check_plagiarism(post_text, retrieved_chunks)))

        # Process results
        for check_name, check_result in checks:
            results["checks"][check_name] = check_result
            if not check_result["pass"]:
                results["overall_pass"] = False
                results["issues"].extend(check_result.get("issues", []))
                results["suggestions"].extend(check_result.get("suggestions", []))

        return results

    def _check_word_count(self, text: str) -> Dict[str, Any]:
        """Check word count requirements - FIXED."""
        word_count = len(text.split())

        if self.min_words <= word_count <= self.max_words:
            return {"pass": True, "word_count": word_count}
        else:
            issues = []
            suggestions = []

            if word_count < self.min_words:
                issues.append(f"Too short: {word_count} words (minimum {self.min_words})")
                suggestions.append(f"Add {self.min_words - word_count} more words with insights or examples")
            else:
                issues.append(f"Too long: {word_count} words (maximum {self.max_words})")
                suggestions.append(f"Remove {word_count - self.max_words} words - be more concise")

            return {
                "pass": False,
                "word_count": word_count,
                "issues": issues,
                "suggestions": suggestions
            }

    def _check_tone(self, text: str) -> Dict[str, Any]:
        """
        Check tone - FIXED.
        
        Adam Grant uses minimal first-person. Check for EXCESSIVE use.
        Was: Require first-person
        Now: Flag if too much first-person
        """
        first_person_words = ['i', 'my', 'me', 'we', 'our', 'us', "i'm", "i've", "we're", "we've"]
        
        words = text.lower().split()
        first_person_count = sum(1 for word in words if word in first_person_words)
        
        # Adam Grant uses 0-3 first-person words max in a 50-word post
        # More than 3 is excessive and sounds too personal
        has_excessive_first_person = first_person_count > 3

        if not has_excessive_first_person:
            return {
                "pass": True,
                "first_person_count": first_person_count,
                "tone": "observational"
            }
        else:
            return {
                "pass": False,
                "first_person_count": first_person_count,
                "tone": "too personal",
                "issues": [f"Excessive first-person ({first_person_count} instances) - should be observational"],
                "suggestions": ["Rewrite using observational tone: 'People do X' not 'I do X' or 'We do X'"]
            }

    def _check_hashtags(self, text: str) -> Dict[str, Any]:
        """Check hashtag count - FIXED."""
        hashtags = re.findall(r'#\w+', text)
        count = len(hashtags)

        if count <= self.max_hashtags:
            return {"pass": True, "hashtag_count": count, "hashtags": hashtags}
        else:
            return {
                "pass": False,
                "hashtag_count": count,
                "hashtags": hashtags,
                "issues": [f"Contains hashtags ({count}) - Adam Grant never uses hashtags"],
                "suggestions": ["Remove all hashtags"]
            }

    def _check_emojis(self, text: str) -> Dict[str, Any]:
        """Check for emojis and special characters."""
        # Check for emoji ranges
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags (iOS)
            "\U00002700-\U000027BF"  # dingbats
            "\U0001f926-\U0001f937"  # gestures
            "\U00010000-\U0010ffff"  # other unicode
            "\u2640-\u2642"  # gender symbols
            "\u2600-\u2B55"  # misc symbols
            "\u200d"  # zero width joiner
            "\u23cf"  # eject symbol
            "\u23e9"  # fast forward
            "\u231a"  # watch
            "\ufe0f"  # variation selector
            "\u3030"  # wavy dash
            "]+",
            flags=re.UNICODE
        )

        has_emojis = bool(emoji_pattern.search(text))

        if not has_emojis:
            return {"pass": True, "has_emojis": False}
        else:
            return {
                "pass": False,
                "has_emojis": True,
                "issues": ["Post contains emojis"],
                "suggestions": ["Remove all emojis - Adam Grant never uses them"]
            }

    def _check_banned_phrases(self, text: str) -> Dict[str, Any]:
        """Check for banned corporate buzzwords."""
        text_lower = text.lower()
        found_phrases = []

        for phrase in self.banned_phrases:
            if phrase in text_lower:
                found_phrases.append(phrase)

        if not found_phrases:
            return {"pass": True, "banned_phrases_found": []}
        else:
            return {
                "pass": False,
                "banned_phrases_found": found_phrases,
                "issues": [f"Contains banned phrases: {', '.join(found_phrases)}"],
                "suggestions": ["Replace buzzwords with simple, direct language"]
            }

    def _check_structure(self, text: str) -> Dict[str, Any]:
        """
        Check post structure - ENHANCED.
        
        Adam Grant uses:
        1. Contrarian opening
        2. Evidence/insight
        3. Quotable conclusion
        """
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        issues = []
        suggestions = []

        # Check paragraph count (Adam Grant typically uses 2-3)
        if len(paragraphs) < 2:
            issues.append("Post should have at least 2 paragraphs")
            suggestions.append("Add a second paragraph with evidence or insight")

        # Check for contrarian structure
        first_para = paragraphs[0] if paragraphs else ""
        
        # Look for contrarian indicators
        contrarian_indicators = [
            'in toxic', 'in healthy',
            'weak leaders', 'strong leaders',
            'people think', 'actually',
            'most believe', 'research shows',
            'common assumption', 'the truth is',
            'vs', 'versus', 'while', 'but'
        ]
        
        has_contrast = any(indicator in first_para.lower() for indicator in contrarian_indicators)
        
        if not has_contrast:
            suggestions.append("Consider adding a contrarian statement or clear contrast")

        # Check for quotable ending
        last_para = paragraphs[-1] if paragraphs else ""
        last_sentence = last_para.split('.')[-2] if '.' in last_para else last_para
        
        is_quotable = len(last_sentence.split()) <= 15 and len(last_sentence.split()) > 0
        
        if not is_quotable:
            suggestions.append("End with a short, quotable statement (under 15 words)")

        # Basic structure check passed if we have 2+ paragraphs
        structure_ok = len(paragraphs) >= 2

        return {
            "pass": structure_ok,
            "paragraph_count": len(paragraphs),
            "has_contrast": has_contrast,
            "has_quotable_ending": is_quotable,
            "issues": issues if not structure_ok else [],
            "suggestions": suggestions
        }

    def _check_plagiarism(self, text: str, retrieved_chunks: List[Dict],
                         window_size: int = 25) -> Dict[str, Any]:
        """
        Check for plagiarism against retrieved chunks.

        Args:
            text: Generated post text
            retrieved_chunks: Retrieved style chunks
            window_size: Word window for plagiarism detection

        Returns:
            Plagiarism check results
        """
        text_words = text.lower().split()
        max_similarity = 0.0
        suspicious_phrases = []

        for chunk in retrieved_chunks:
            chunk_text = chunk.get('chunk_text', '').lower()
            chunk_words = chunk_text.split()

            # Check sliding windows
            for i in range(len(text_words) - window_size + 1):
                window = text_words[i:i + window_size]

                # Compare against chunk
                for j in range(len(chunk_words) - window_size + 1):
                    chunk_window = chunk_words[j:j + window_size]

                    # Calculate similarity
                    similarity = SequenceMatcher(None, window, chunk_window).ratio()
                    if similarity > max_similarity:
                        max_similarity = similarity

                    # Flag high similarity
                    if similarity > 0.8:  # 80% similar
                        phrase = ' '.join(window)
                        suspicious_phrases.append({
                            "phrase": phrase,
                            "similarity": similarity,
                            "chunk_id": chunk.get('chunk_id', 'unknown')
                        })

        # Determine pass/fail
        plagiarism_threshold = 0.9  # Very strict
        has_plagiarism = max_similarity > plagiarism_threshold

        result = {
            "pass": not has_plagiarism,
            "max_similarity": max_similarity,
            "suspicious_phrases": suspicious_phrases[:3]  # Top 3
        }

        if has_plagiarism:
            result["issues"] = [f"Potential plagiarism detected (similarity: {max_similarity:.2f})"]
            result["suggestions"] = ["Rephrase content to be more original"]

        return result


# Example usage and testing
if __name__ == "__main__":
    # Test with sample posts
    checker = PostChecker()
    
    test_posts = [
        {
            "name": "Good Adam Grant Style",
            "text": "Diverse teams don't just think differently—they solve problems better. Research shows heterogeneous groups generate more innovative solutions. Yet we often mistake debate for delay. In fast-moving environments, seeking perfect consensus leads to analysis paralysis. We celebrate wins but bury losses. That's backwards. Failures reveal blind spots.",
            "expected": True
        },
        {
            "name": "Too Long with Hashtags",
            "text": "I've seen how homogeneous thinking can cripple problem-solving within organizations. When teams lack diverse perspectives, they fall into groupthink and miss important insights. It's crucial to create environments where different viewpoints are valued and encouraged. By embracing diversity, we unlock innovation and drive better decision-making. #ProblemSolving #Diversity #Leadership",
            "expected": False
        }
    ]
    
    print("=" * 60)
    print("Post Checker - Test (FIXED VERSION)")
    print("=" * 60)
    
    for test in test_posts:
        print(f"\n📝 Test: {test['name']}")
        print(f"Expected to pass: {test['expected']}")
        print("-" * 60)
        
        result = checker.check_post(test['text'])
        print(f"Overall pass: {result['overall_pass']}")
        print(f"Word count: {result['checks'].get('word_count', {}).get('word_count', 0)}")
        print(f"Tone: {result['checks'].get('tone', {}).get('tone', 'unknown')}")
        print(f"Hashtags: {result['checks'].get('hashtags', {}).get('hashtag_count', 0)}")
        
        if result['issues']:
            print(f"Issues: {result['issues']}")
        if result['suggestions']:
            print(f"Suggestions: {result['suggestions']}")
    
    print("\n" + "=" * 60)
    print("✓ FIXED Validation Rules:")
    print("  - Word count: 40-70 words (was 120-220)")
    print("  - Hashtags: 0 allowed (was 0-4)")
    print("  - First-person: Check for EXCESSIVE use (was require it)")
    print("  - Added contrarian structure check")
    print("  - Added quotable ending requirement")