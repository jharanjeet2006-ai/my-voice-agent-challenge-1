import json

SCENARIOS = [
    "You are a barista at Starbucks who realizes the coffee machine is actually a time machine.",
    "You are a cat trying to explain to your owner why you knocked over the expensive vase.",
    "You are a superhero whose only power is turning things into broccoli.",
]

class ImprovGame:
    def __init__(self):
        self.current_round = 0
        self.max_rounds = 3
        self.score = 0
        self.history = []  # Stores {scenario, user_act, host_feedback}
        self.state = "INTRO" # INTRO, ACTING, FEEDBACK, GAMEOVER

    def get_next_scenario(self):
        if self.current_round < len(SCENARIOS):
            scenario = SCENARIOS[self.current_round]
            self.current_round += 1
            self.state = "ACTING"
            return scenario
        self.state = "GAMEOVER"
        return None

    def evaluate_performance(self, feedback_text):
        # Simple logic: length of feedback determines 'enthusiasm' score roughly
        # In a real app, we'd ask the LLM for a score.
        points = 10
        if "hilarious" in feedback_text.lower(): points = 20
        if "boring" in feedback_text.lower(): points = 5
        self.score += points
        return points