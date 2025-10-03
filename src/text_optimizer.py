"""
Text optimization and summarization for user-friendly display.
"""

import re
from typing import Dict, Any


class TextOptimizer:
    """Optimizes text length and readability for better UX."""

    @staticmethod
    def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
        """Truncate text to maximum length while preserving word boundaries."""
        if len(text) <= max_length:
            return text

        # Find the last space before the max_length
        truncated = text[:max_length - len(suffix)]
        last_space = truncated.rfind(' ')

        if last_space > max_length * 0.8:  # If we found a space reasonably close
            return truncated[:last_space] + suffix
        else:
            return truncated + suffix

    @staticmethod
    def summarize_description(description: str, max_length: int = 300) -> str:
        """Summarize a description to be more concise."""
        # Remove redundant phrases
        description = re.sub(r'\b(you find yourself|you are|you see|you notice)\b', '', description, flags=re.IGNORECASE)
        description = re.sub(r'\s+', ' ', description).strip()

        # Extract the most important sentence (usually the first one with action)
        sentences = description.split('.')
        if len(sentences) > 1:
            # Find the sentence with the most action/tension
            action_words = ['tension', 'crisis', 'urgent', 'danger', 'conflict', 'problem', 'threat', 'challenge']
            best_sentence = sentences[0]

            for sentence in sentences[:3]:  # Check first 3 sentences
                if any(word in sentence.lower() for word in action_words):
                    best_sentence = sentence
                    break

            description = best_sentence.strip()

        return TextOptimizer.truncate_text(description, max_length)

    @staticmethod
    def optimize_dilemma(dilemma: str, max_length: int = 200) -> str:
        """Optimize dilemma text to be concise and clear."""
        # Remove introductory phrases
        dilemma = re.sub(r'^(given|considering|now|in this situation|after|following|due to)[^,]*,?\s*', '', dilemma, flags=re.IGNORECASE)
        dilemma = re.sub(r'\b(do you|will you|how do you|what do you)\b', 'Do you', dilemma, flags=re.IGNORECASE)

        return TextOptimizer.truncate_text(dilemma, max_length)

    @staticmethod
    def optimize_stakes(stakes: str, max_length: int = 150) -> str:
        """Optimize stakes text to be punchy."""
        # Remove redundant phrases
        stakes = re.sub(r'\b(if you|should you|when you|the outcome)\b', '', stakes, flags=re.IGNORECASE)
        stakes = re.sub(r'\s+', ' ', stakes).strip()

        return TextOptimizer.truncate_text(stakes, max_length)

    @staticmethod
    def optimize_time_pressure(time_pressure: str, max_length: int = 100) -> str:
        """Optimize time pressure to be urgent and brief."""
        # Focus on the urgency
        time_pressure = re.sub(r'\b(because|since|as|due to the fact that)\b', '', time_pressure, flags=re.IGNORECASE)
        time_pressure = re.sub(r'\s+', ' ', time_pressure).strip()

        return TextOptimizer.truncate_text(time_pressure, max_length)

    @staticmethod
    def optimize_npc_description(description: str, max_length: int = 200) -> str:
        """Optimize NPC description to highlight key features."""
        # Remove redundant descriptors
        description = re.sub(r'\b(appears to be|seems to be|looks like)\b', 'is', description, flags=re.IGNORECASE)
        description = re.sub(r'\s+', ' ', description).strip()

        return TextOptimizer.truncate_text(description, max_length)

    @staticmethod
    def optimize_scenario_title(title: str, max_length: int = 30) -> str:
        """Optimize scenario title to be punchy."""
        # Remove articles and prepositions
        title = re.sub(r'\b(the|a|an|in|at|on|with|for)\b', '', title, flags=re.IGNORECASE)
        title = re.sub(r'\s+', ' ', title).strip()

        return TextOptimizer.truncate_text(title, max_length)

    @staticmethod
    def optimize_all_scenario_text(scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize all text in a scenario for better UX."""
        optimized = scenario.copy()

        if 'title' in optimized:
            optimized['title'] = TextOptimizer.optimize_scenario_title(optimized['title'])

        if 'description' in optimized:
            optimized['description'] = TextOptimizer.summarize_description(optimized['description'])

        if 'current_dilemma' in optimized:
            optimized['current_dilemma'] = TextOptimizer.optimize_dilemma(optimized['current_dilemma'])

        if 'stakes' in optimized:
            optimized['stakes'] = TextOptimizer.optimize_stakes(optimized['stakes'])

        if 'time_pressure' in optimized:
            optimized['time_pressure'] = TextOptimizer.optimize_time_pressure(optimized['time_pressure'])

        return optimized

    @staticmethod
    def optimize_npc_text(npc: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize NPC text for better display."""
        optimized = npc.copy()

        if 'description' in optimized:
            optimized['description'] = TextOptimizer.optimize_npc_description(optimized['description'])

        if 'background' in optimized:
            optimized['background'] = TextOptimizer.truncate_text(optimized['background'], 200)

        if 'personality' in optimized:
            optimized['personality'] = TextOptimizer.truncate_text(optimized['personality'], 150)

        return optimized


# Global text optimizer instance
text_optimizer = TextOptimizer()