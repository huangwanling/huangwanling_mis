from google import genai

client = genai.Client(api_key='AIzaSyCr9vcVKERWopUtYfHfyh20UdhDIt_5FZQ')

# 直接體驗最新一代的 3.5 Flash 
response = client.models.generate_content(
    model='gemini-3.5-flash',
    contents='請問靜宜資管的評價?',
)

print(response.text)

pip install google-genai
