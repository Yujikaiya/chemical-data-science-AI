from openai import OpenAI
client = OpenAI()
print([m.id for m in client.models.list().data if "4o" in m.id])
