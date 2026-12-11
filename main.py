import os
from dotenv import load_dotenv
from openai import (
     APIConnectionError,
     APIStatusError,
     APITimeoutError,
     AuthenticationError,
     OpenAI,
     RateLimitError,
)


system_prompt="Bạn là trợ lý AI hữu ích, trả lời ngắn gọn bằng tiếng Việt."
max_history = 10

def create_client() -> tuple[OpenAI, str]:
    load_dotenv()
    model = os.getenv("LLM_MODEL","deepseek-v4.1-flash")
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    if not api_key or not base_url: raise ValueError("Missing api_key or base_url")
    client = OpenAI(
         api_key=api_key,
         base_url=base_url,
         timeout=30.0,
    )
    return(client,model)


def stream_reply(
          client:OpenAI,
          model:str,
          messages:list[dict[str,str]],
          temperature: float = 0.7,
          
) -> str:
    stream = client.chat.completions.create(model = model,messages= messages,temperature=temperature,stream=True)
    chunks:list[str] = []
    for chunk in stream:
        if not chunk.choices: continue
        delta_text = chunk.choices[0].delta.content
        if delta_text is not None:
            print(delta_text,end="",flush=True)
            chunks.append(delta_text)
    print()
    return "".join(chunks)

def main() -> None:
    client,model = create_client()
    history: list [dict[str,str]] = []
    
    try:
        while True:
            

            user_input = input ("\nBạn: ").strip()
            if not user_input: continue
            if user_input.lower() in {"exit", "quit"}: break
            if user_input.lower() == "/reset" : 
                history.clear()
                print ("Deleted")
                continue
            messages_to_send = [{"role": "system", "content": system_prompt},  *history[-max_history:],  {"role": "user", "content": user_input}]
            

            print("Bot: ",end="",flush=True)
            try:
                full_reply = stream_reply(client, model, messages_to_send)
            except (APIConnectionError,
                APIStatusError,
                APITimeoutError,
                AuthenticationError,
                RateLimitError) as exc:
                
                    print(f"\nLỗi {exc}")
                    continue    

            
            history.append({"role": "user", "content": user_input})

        
            history.append({"role": "assistant", "content": full_reply})
    except (KeyboardInterrupt,EOFError):
        print("Tạm biệt!")


if __name__ == "__main__":
    main()
