# Andaaz Se

A lot of winter cooking at home is done "andaaz se": thoda sa adrak, do chammach patti, boil it till the colour looks right. Nobody measures anything, and nobody writes it down. So when I'm away from home and try to make the same chai, it never comes out the same.

Andaaz Se takes a recording of someone talking while they cook and turns it into a recipe you can actually follow. Each step keeps the cook's own words and the "you'll know it's done when..." cue, and you can play back just that bit of the recording.

Made for the WeMakeDevs x AWS Winter Hackathon, December 2026.

## How it works

1. You record yourself (or anyone) cooking and talking, in Hindi, English or a mix, or upload a voice note.
2. The audio goes to S3 and Amazon Transcribe turns it into text with timestamps. I turned on multi-language detection (hi-IN + en-IN) because nobody at home talks in only one language.
3. A Strands agent running on Bedrock reads the timestamped transcript and returns a structured recipe (ingredients, steps, cues, tips).
4. The web page shows one step at a time, with a button to hear that step from the original audio.

```mermaid
flowchart LR
  A[Browser] -->|audio| B[FastAPI]
  B --> C[(S3)]
  B --> D[Transcribe]
  D --> C
  B --> E[Strands agent]
  E --> F[Bedrock]
  E --> G[kitchen_measure tool]
  B -->|recipe| A
```

## The tricky part

When you say "adrak ka itna bada tukda" you're showing it with your hand. The audio has nothing about how big "itna" is, and I didn't want the model to quietly make up a number. So:

- Home measures like katori, chammach, chutki and mutthi go through a small lookup tool (`app/kitchen.py`). The agent has to call it, so "do chammach" gives the same estimate every time and says how confident it is.
- If something was shown by hand, is "andaaz se", or the lookup isn't confident, the step gets a question for the cook ("How much ginger: about 1 inch or more?"). You type the answer once and it's saved with the recipe.
- Every step keeps its timestamp, so the cook's original words never get lost.

## Running it locally

You need Python 3.10+, an AWS account, and credentials set up with `aws configure` (I used us-east-1).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
aws s3 mb s3://your-bucket-name --region us-east-1
```

Put the bucket name in `.env`, then:

```bash
uvicorn app.main:app --reload
```

and open http://localhost:8000.

Quick check that Bedrock works before anything else:

```bash
python -c "from strands import Agent; print(Agent(callback_handler=None)('Say hi in Hindi'))"
```

If that gives an access error, enable the Anthropic Claude models under Model access in the Bedrock console.

The IAM user needs S3 get/put on the bucket, `transcribe:StartTranscriptionJob` and `transcribe:GetTranscriptionJob`, and `bedrock:InvokeModel` / `bedrock:InvokeModelWithResponseStream`.

To test without recording anything, use the "Paste transcript" tab with `samples/adrak_chai_transcript.txt`.

## Files

- `app/main.py`: API routes (upload, status, recipe, answers, audio)
- `app/aws.py`: S3 and Transcribe calls, groups words into timestamped lines
- `app/agent.py`: the Strands agent and its prompt
- `app/kitchen.py`: home measure lookup
- `app/models.py`: recipe schema
- `static/index.html`: the whole frontend

## If I had more time

- Short video clips per step, since a lot of cues are visual
- Saving recipes to a shared family cookbook (Cognito + DynamoDB)
- Deploying it on Lambda with SAM instead of running it locally

Built with Strands Agents, FastAPI and boto3.
