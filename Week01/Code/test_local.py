from openai import OpenAI

client = OpenAI(
    base_url="http://192.168.1.17:1234/v1",
    api_key="lm-studio",
)

prompt = [
    {
        "role": "user",
        "content": "Đặt tên cho một con mèo",
    },
]

for temp in [0.0, 0.2, 0.6, 1]:
    response = client.chat.completions.create(
        model="google/gemma-4-26b-a4b",
        messages=prompt,
        temperature=temp,
    )
    print(f"temperature={temp}: {response.choices[0].message.content.strip()}")
