from google import genai

client = genai.Client(api_key='AIzaSyCr9vcVKERWopUtYfHfyh20UdhDIt_5FZQ')

Question = input("請問您要問AI甚麼問題?")
# 直接體驗最新一代的 3.5 Flash 
response = client.models.generate_content(
    model='gemini-3.5-flash',
    contents=Question,
)

print(response.text)
