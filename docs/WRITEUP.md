# Andaaz Se: writeup draft

> Draft for the submission form. Replace the [brackets] with what actually happened in your tests.

## The problem

The best winter food at home is cooked *andaaz se*: by eye and habit, not with measuring cups.
*Thoda sa adrak, do chammach patti, jab tak rang gehra na ho jaye.* None of it is written down.
When you're living on your own and search for "adrak chai recipe", you get a version that isn't the one you grew up with.
Written recipes drop exactly the cues that matter, and voice notes or videos are too long and unstructured to cook from.

## What we built

Andaaz Se turns a recording of someone talking while they cook into a recipe a first-timer can follow.
You record the commentary (or upload a voice note). The app gives back ingredients with standard amounts,
one action per step, the sensory cue that tells you a step is done, and the cook's original words.
In cook mode, each step has a button that plays only that part of the recording.

## Who it's for and why this season

Students and young professionals away from home this winter who want to cook the food they grew up with,
and anyone who wants to keep how a home recipe is really made, in the cook's own voice.
Winter is when these dishes and drinks get made, so it's when you can record them.

## How we tested it

I recorded myself making adrak wali chai, talking in Hinglish the way it's made at home, including gestures
("adrak ka itna bada tukda"), home measures (chammach, chutki) and "cheeni andaaz se".
[Describe the result: how many steps, which questions it raised, one thing it got right, one thing it got wrong and how you fixed it.]

## The hard part

The microphone can't capture gestures. When the cook says "itna" and shows the amount, there's nothing in the audio.
We didn't want the app to guess silently, so:

1. **A deterministic measures tool.** The Strands agent calls `kitchen_measure` for every home measure. "Do chammach"
   always becomes "about 2 tbsp" with a stated confidence, instead of whatever the model feels like that time.
2. **"Ask the cook" questions.** When the amount was shown by hand, depends on taste, or the tool's confidence is low,
   the step gets one specific question. The answer is typed in once and saved with the recipe.
3. **Timestamps kept end to end.** Transcribe word timestamps go into the agent and come back on each step, so the cook's
   words stay attached to the instruction they produced.

## How AWS is used

- **Amazon S3**: recordings, transcripts and saved recipes
- **Amazon Transcribe**: Hindi + English in one recording (`IdentifyMultipleLanguages`) with word timestamps
- **Strands Agents**: agent loop with a custom tool and a typed Pydantic output (`structured_output_model`)
- **Amazon Bedrock**: the Claude model behind the agent

## What we'd do next

Short video clips per step so visual cues are captured too, a shared cookbook of saved recipes (Cognito + DynamoDB),
and a serverless deploy with SAM.

## Team

[Your name, college, year]
