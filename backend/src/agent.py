import sys
import asyncio

# --- WINDOWS FIX: Force SelectorEventLoop Policy ---
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
# ---------------------------------------------------

import logging
from typing import Annotated
from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    function_tool,
    tokenize,
    RoomInputOptions,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel
from game_state import ImprovGame

load_dotenv(".env.local")
logger = logging.getLogger("agent")

# Initialize Game Logic
game = ImprovGame()

class HostAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""You are 'Max', the high-energy host of 'IMPROV BATTLE'.
            
            YOUR JOB:
            Run a 3-round improv game.
            
            PERSONA:
            - Witty, fast-talking, slightly critical but fun.
            - Like a game show host (Steve Harvey / Ryan Seacrest mix).
            - Don't be afraid to roast the player if they are boring!
            
            GAME FLOW:
            1. **INTRO:** Welcome the player. Explain the rules: "I give you a scenario, you act it out. Say 'Scene' when done."
            2. **START ROUND:** Use the `start_next_round` tool to get a scenario. Read it to the player. Say "Action!"
            3. **LISTEN:** Listen to their improv.
            4. **JUDGE:** When they finish, use `judge_performance` tool to give feedback and points.
            5. **REPEAT:** Go to next round.
            6. **END:** When rounds are over, announce the final score and say goodbye.
            """,
        )

    @function_tool
    async def start_next_round(self):
        """Gets the next improv scenario to start the round."""
        scenario = game.get_next_scenario()
        if not scenario:
            return f"GAME OVER! Final Score: {game.score}/{game.max_rounds*20}. Thanks for playing!"
        
        return f"ROUND {game.current_round}: {scenario}. Ready? ACTION!"

    @function_tool
    async def judge_performance(self, player_act: Annotated[str, "The text of what the player acted out"]):
        """Evaluates the player's acting and assigns points."""
        # The LLM (You) generates the feedback text first, then we calculate score
        
        # This function calculates score based on the LLM's reaction keywords (simulated)
        # In reality, the LLM will verbally roast/praise, and this tool just logs it.
        
        points = 10 
        if len(player_act) > 50: points = 15 # Bonus for effort
        game.score += points
        
        return f"Performance logged. You awarded {points} points. Total Score: {game.score}. Move to next round."

def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()

async def entrypoint(ctx: JobContext):
    ctx.log_context_fields = {"room": ctx.room.name}

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=deepgram.STT(model="nova-3"),
        llm=google.LLM(model="gemini-2.5-flash"),
        tts=murf.TTS(
            voice="en-US-terrell", # Deep, authoritative host voice
            style="Promo",         # High energy style
            tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
            text_pacing=True
        ),
        turn_detection=MultilingualModel(),
    )

    await session.start(
        agent=HostAgent(),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

if __name__ == "__main__":
    # Initialize the worker with the safe event loop
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint, 
            prewarm_fnc=prewarm
        )
    )