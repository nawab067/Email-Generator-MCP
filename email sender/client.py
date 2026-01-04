from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import asyncio
from dotenv import load_dotenv
import os
import json
load_dotenv()


class CustomJsonEncoder(json.JSONEncoder):
    def default(self, obj):

        if hasattr(obj, "content"):
            return {"type": obj.__class__.__name__, "content": obj.content}
        return super().default(obj)

async def main():
    to_email= input("Enter recipient email address: ")
    subject= input("Enter email subject: ")
    about= input("Enter what the email is about: ")
    sender_name= input("Enter your name (for signature, optional): ")
    
    client= MultiServerMCPClient({
        "email_sender":{
            "command": "python",
            "args": [ "ai_email.py"],
            "transport": "stdio",
        }
    })
    
    print("🔹 Starting MCP Client...")
    gemini_api_key = os.getenv("google_api_key")
    if not gemini_api_key:
        raise ValueError("❌ Google API key not found. Please set 'google_api_key' in your .env file.")
    
    tools = await client.get_tools()
    
    llm= ChatGoogleGenerativeAI(
        api_key=os.getenv("google_api_key"),
        model="gemini-2.0-flash",
        max_retries=2,
        temperature=0,
    )
    
    agent= create_react_agent(llm, tools)
    signature= f"\n\nBest regards,\n{sender_name}" if sender_name else ""
    
    prompt = (
    f"Generate an email to {to_email} with subject '{subject}'. "
    f"The email should clearly explain about {about}. "
    f"Use a professional tone and keep it concise. "
    f"Include the following signature at the end: {signature}. "
    f"Send the email using the tool once if ready."
)

    print("constructed Prompt:\n",prompt)
    agent_response = await agent.ainvoke({
    "input": prompt,
    "messages": [{"role": "user", "content": prompt}]
})
 
    
    print("Agent response:")
    
    print(json.dumps(agent_response, indent=2, cls=CustomJsonEncoder))
    return json.dumps(agent_response, indent=2, cls=CustomJsonEncoder)
   

if __name__ == "__main__":
    asyncio.run(main())
    
    