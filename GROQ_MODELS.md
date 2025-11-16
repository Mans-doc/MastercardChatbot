# 🔄 Groq Models - Updated

## Model Deprecation

The model `llama-3.1-70b-versatile` has been decommissioned by Groq.

## Current Recommended Models

### ✅ Updated to: `llama-3.3-70b-versatile`

**Status:** Latest and supported
**Speed:** Very fast
**Quality:** Excellent

### Alternative Models (if needed)

1. **llama-3.3-70b-versatile** (current)
   - Latest Llama 3.3 model
   - Best quality
   - Recommended ✅

2. **mixtral-8x7b-32768**
   - Mixtral model
   - Good for multilingual
   - Fast

3. **gemma-7b-it**
   - Google's Gemma
   - Smaller, faster
   - Good for simple tasks

4. **llama-3.2-90b-vision-preview**
   - Vision model
   - If you need image support

## How to Change Model

Edit `nlp_engine.py`, line ~45:

```python
self.llm = ChatGroq(
    model="llama-3.3-70b-versatile",  # Change this
    temperature=0.7,
    api_key=settings.groq_api_key
)
```

## Check Available Models

Visit: https://console.groq.com/docs/models

## After Update

1. ✅ Code updated to `llama-3.3-70b-versatile`
2. Restart backend: `python main.py`
3. Test: "hi" should work now

