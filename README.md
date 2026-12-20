# Andaaz Se

A lot of winter cooking at home is done "andaaz se": thoda sa adrak, do chammach patti, boil it till the colour looks right. Nobody measures anything, and nobody writes it down. So when I'm away from home and try to make the same chai, it never comes out the same.

Andaaz Se takes a recording of someone talking while they cook and turns it into a recipe you can actually follow. Each step keeps the cook's own words and the "you'll know it's done when..." cue, and you can play back just that bit of the recording.

Made for the WeMakeDevs x AWS Winter Hackathon, December 2026.

## How it works

1. You record yourself (or anyone) cooking and talking, in Hindi, English or a mix, or upload a voice note.
2. The recording is stored in Amazon S3, and that's also where the app plays it back from.
3. Amazon Transcribe turns it into text with word timestamps. I turned on multi-language detection (hi-IN + en-IN) because nobody at home talks in only one language. The app groups the words into short timestamped lines.
4. A Strands agent (AWS's open-source agent SDK) reads the timestamped lines, calls a kitchen-measures tool, and returns a structured recipe (ingredients, steps, cues, tips).
5. The web page shows one step at a time, with a button to hear that step from the original audio.

```mermaid
flowchart LR
  A[Browser] -->|audio| B[FastAPI]
  B --> C[(Amazon S3)]
  C --> D[Amazon Transcribe]
  D --> E[Strands agent]
  E --> G[kitchen_measure tool]
  E --> F[Model: Gemini / Bedrock]
  B -->|recipe| A
```

### What runs where (and why)

| Step | What I used |
|---|---|
| Storing and playing back the recording | **Amazon S3** |
| Speech to text (Hindi + English, word timestamps) | **Amazon Transcribe** with `hi-IN` + `en-IN` language detection |
| The agent loop, tool calls and typed output | **Strands Agents** (AWS open source) |
| The model behind the agent | Gemini (`gemini-3.6-flash`) |

I built the agent for Amazon Bedrock first (`MODEL_PROVIDER=bedrock`, tested with Amazon Nova). My AWS account was created during the hackathon, and Bedrock calls were refused on it ("Operation not allowed") even after upgrading to the paid plan, so I added a Gemini option to Strands to keep going. Switching back is just a change in `.env`, with no code changes:

```
MODEL_PROVIDER=bedrock
BEDROCK_MODEL_ID=amazon.nova-pro-v1:0
```

There's also `TRANSCRIBER=gemini` for AWS free-plan accounts, where Amazon Transcribe isn't available.

## The tricky part

When you say "adrak ka itna bada tukda" you're showing it with your hand. The audio has nothing about how big "itna" is, and I didn't want the model to quietly make up a number. So:

- Home measures like katori, chammach, chutki and mutthi go through a small lookup tool (`app/kitchen.py`). The agent has to call it, so "do chammach" gives the same estimate every time and says how confident it is.
- If something was shown by hand, is "andaaz se", or the lookup isn't confident, the step gets a question for the cook ("How much ginger: about 1 inch or more?"). You type the answer once and it's saved with the recipe.
- Every step keeps its timestamp, so the cook's original words never get lost.

## Running it locally

You need Python 3.10+, an AWS account with credentials set up via `aws configure` (I used us-east-1), and a Gemini API key from aistudio.google.com if you use the Gemini options.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
aws s3 mb s3://your-bucket-name --region us-east-1
```

Put the bucket name in `.env`. For the setup I used, also add:

```
MODEL_PROVIDER=gemini
GEMINI_API_KEY=your-key
GEMINI_MODEL_ID=gemini-3.6-flash
```

Then:

```bash
uvicorn app.main:app --reload
```

and open http://localhost:8000.

If you're using Bedrock instead, check it works first:

```bash
python -c "from strands import Agent; print(Agent(callback_handler=None)('Say hi in Hindi'))"
```

If that gives an access error, enable the Anthropic Claude models under Model access in the Bedrock console.

The IAM user needs S3 get/put on the bucket, `transcribe:StartTranscriptionJob` and `transcribe:GetTranscriptionJob`, and `bedrock:InvokeModel` / `bedrock:InvokeModelWithResponseStream`.

To test without recording anything, use the "Paste transcript" tab with `samples/adrak_chai_transcript.txt`.

## Files

- `app/main.py`: API routes (upload, status, recipe, answers, audio)
- `app/aws.py`: S3 and Transcribe calls, groups words into timestamped lines
- `app/transcribe_gemini.py`: Gemini transcription (used when `TRANSCRIBER=gemini`)
- `app/agent.py`: the Strands agent and its prompt
- `app/kitchen.py`: home measure lookup
- `app/models.py`: recipe schema
- `static/index.html`: the whole frontend

## If I had more time

- Short video clips per step, since a lot of cues are visual
- Saving recipes to a shared family cookbook (Cognito + DynamoDB)
- Deploying it on Lambda with SAM instead of running it locally

Built with Amazon S3, Amazon Transcribe, Strands Agents, FastAPI, boto3 and the Gemini API.
