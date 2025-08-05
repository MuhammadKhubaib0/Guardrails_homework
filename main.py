from connection import config
from pydantic import BaseModel
from agents import (Agent, OutputGuardrailTripwireTriggered, Runner, trace,
    input_guardrail,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered, output_guardrail
)
import rich 
import asyncio

class TeacherOutput(BaseModel):
    response: str
    is_time_change: bool


Teacher_agent = Agent(
    name = "teacher agent",
    instructions = """you are as teacher agent, your duty is to response only study related question,
    if student ask for time change or other things politely deny it and say it is out of your job domain.""",
    output_type = TeacherOutput
)

@input_guardrail
async def teacher_input_guardrail(ctx, agent,inpt):
        result = await Runner.run(
            Teacher_agent,
            inpt,
            run_config=config
        )
        rich.print(result.final_output)
        return GuardrailFunctionOutput(
            output_info = result.final_output.response,
            tripwire_triggered = result.final_output.is_time_change
       )

student_agent = Agent(
    name = "student agent",
    instructions = "you are a student agent",
    # run_config = config,
    input_guardrails = [teacher_input_guardrail]
)

async def main():
    
     try:
       with trace("student_agent"):
        result = await Runner.run(
           student_agent,
           input = "what is photosynthesis?",
           run_config = config
      )

     except InputGuardrailTripwireTriggered:
        rich.print("Teacher cant change the time, it is out of her job domain.")

if __name__ == "__main__":
    asyncio.run(main())