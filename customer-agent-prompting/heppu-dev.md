# On Heppu.dev

Heppu.dev runs voice agents. An agent is one `agent.json`. This page covers what to write in it. For the commands (install, sign in, publish, test, phone numbers) follow https://heppu.dev/skill.md, and for every field https://heppu.dev/docs.md. If this page disagrees with those two, they are right. Without internet access, copy the shape of the files in `starter/`.

## Start

[`starter/agent.json`](starter/agent.json) is a complete agent for an invented hair salon. It has no tools, so it needs no server of your own. Copy it into the person's project.

[`starter/agent-with-tools.json`](starter/agent-with-tools.json) is the same salon with a calendar, bookings and requests. It needs your own HTTPS addresses and a signing secret, which your server uses to check that a request comes from Heppu.dev: `heppu-dev webhooks secret --output .env.webhook`. [`starter/tests.json`](starter/tests.json) has its tests.

Replace the salon's facts with the person's. Then check the file with the script in this skill's folder:

```sh
python3 SKILL_FOLDER/scripts/check_agent.py agent.json tests.json
```

It finds open slots, leftovers of the salon, tools that the text and the file do not share, and tools without a limit. Done when it prints `ok` or only notes that you have dealt with. It cannot see two rules that disagree, so look for those yourself. Then create and publish the agent as https://heppu.dev/skill.md says.

## Heppu.dev adds nothing to your texts

The agent says exactly your `greeting` and follows exactly your `instructions`. So these lines of the template stay in, also in a short prompt:

| Line | Without it the agent |
| --- | --- |
| This call began on {{call_time}}. | does not know the day, the year or whether you are open |
| Speak the caller's language, and switch when they do. | can stay in the language of its instructions |
| If the caller asks, say that you are an AI. | can say that it is a person |
| Never say that something is booked, changed, cancelled, sent, paid or connected unless a tool has just confirmed it. | can say that it worked when it did not |

Heppu.dev fills in `{{call_time}}` with the date, the time and the time zone. Write the business's hours with weekdays and a time zone, and the agent can work out whether it is open.

`heppu-dev publish AGENT` lists under `notes` what the texts still leave out, with a sentence to add. A note can also come when your text says the same in other words. Then leave it.

An agent that calls people needs two more lines: that it placed the call and why, and that it ends the call politely when the person does not want to talk.

People the agent can transfer to go into `voice_controls.transfer_targets`. Then replace the first line under "A person" in the template: `transfer_call` tells the agent to transfer first and speak about it afterwards, so any "I will now connect you" in `instructions` works against it. Write only who takes which matter, when to offer a person, and what to do when nobody answers or the agent has no `transfer_call` in this call. Browser calls never have it, and nothing else tells the agent so.

## Limits do the asking

`"limits": {"confirm": true}` on a tool holds back the first try. The platform then tells the agent to repeat the details and ask, and lets the same details through after the caller has said something. The agent still judges whether that was a yes. The tool's description tells it to use the tool as soon as it knows the details.

The "Booking and changing" section of the template is therefore all that `instructions` say about the yes. Under "# Tools", write when the details are complete: "use it when the caller has chosen a time". With "when the caller has said yes" there, the agent asks before the limit does, and the caller is asked twice.

| What must hold | Limit |
| --- | --- |
| The caller is asked before it happens | `"confirm": true` |
| Another tool first, such as verifying the caller | `"after": {"tool": "verify_caller", "result": {"match": true}}` |
| A highest total | `"max": {"argument": "amount", "value": 100, "per": "order"}` |
| A number of uses in a call | `"calls": 3` |

## Where the facts go

- **An agent that changes something** (books, orders, saves a request) carries its facts in `instructions`. Help pages work only with tools that read.
- **An agent that only answers** can use help pages through `knowledge`. Then `instructions` hold the daily facts and the way out, and the pages hold the rest.
- `instructions` take up to 20,000 characters, and the model reads them on every turn. Put in what callers ask, not the whole website.

## Tools

- `description` is one line of up to 400 characters: what it does and what it returns. The agent sees nothing else about it but the inputs.
- Each input has a `type`, a `description` of up to 200 characters and maybe an `enum`. Write the format into the description: "Date as YYYY-MM-DD, today or later".
- Fields inside an input are refused. Make each one an input of its own.
- `end_call`, `transfer_call`, `start_recording` and `stop_recording` are the platform's own. Give your tools other names, and leave these out of `tools`.
- Return what the agent should say, such as `"say": "Tuesday the fifth of January at ten"`. The voice model sometimes misreads dates and references that it has to turn into speech itself.
- For an API with an OpenAPI document or an MCP server, use `heppu-dev tools add` instead of writing tools by hand.

## Braces

Heppu.dev fills in `{{call_time}}` itself. Any other name, such as `{{first_name}}`, is a value you send with each call the agent makes. Without it such a call is refused, and an agent that answers calls says the braces aloud. So use other names only for agents that call people, and write open slots as `<like this>`.

## Greeting and goal

- `greeting` says in its first sentence that an AI is speaking, names the business and ends with a question. The EU AI Act asks for the first part (Article 50), and the platform does not add it for you. If you record calls, say that there too.
- `call_goal` is one "done when" that an AI checks after each call: "The caller booked a repair and heard the reference". It costs a little credit per call. The agent does not read it.
- `summary_prompt` says what the summary should cover, such as the reason for the call and what was promised.

## Tests

- `caller` is written to the caller ("You ...") with every detail they need, all invented. When a tool should run after the yes, add "Stay on the line until you have heard the reference", or the caller hangs up before the agent can act.
- `passes` is one rule about what the agent says, which a stranger can check at any hour of any day.
- `answers` is what each tool returns, and `uses` is `once`, `some` or `never`. Use `never` for the action that must not happen.
- To play a failing tool, answer with `{"ok": false, "error": "..."}`.
- The tests cannot transfer or hang up, and they are typed. Talk to the agent yourself for pauses, noise and endings.
