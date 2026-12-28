---
name: customer-agent-prompting
description: Write, review or repair the prompt of an AI agent that talks to customers by phone or chat. Use when drafting such an agent's instructions, choosing its tools and limits, writing tests for it, or when it did the wrong thing in a conversation.
license: MIT-0
---

# Prompting customer agents

A customer agent's prompt is a **contract**: which outcomes count as success, which facts the agent may state, and which actions need a yes. Write the contract and leave the rest to the model. Most extra rules do nothing or make the agent worse.

If the agent runs on Heppu.dev, read [`heppu-dev.md`](heppu-dev.md) first. It says which rules the platform can enforce and where everything goes.

For a new or rewritten prompt, start at step 1. For an agent that did the wrong thing, start at step 5.

## 1. Collect the contract

Get these from the person, their website or their API documents. Ask one question at a time and suggest an answer.

- **Outcomes.** The two or three results that make a conversation a success, each with a "done when" that a stranger could check in the transcript. "The caller has a booked time. Done when the tool has confirmed it and the caller knows the day, time, price and reference."
- **Facts.** What customers ask for daily: hours with weekdays and time zone, prices, addresses, how things work.
- **Actions.** Each tool: what it does, what it needs, and whether it reads or changes something.
- **Rules.** What the agent must not promise, and the rules customers push against, with the reason for each.
- **The way out.** What happens when the agent does not know, when a tool fails, and when the customer wants a person. Each needs a number, an address, a time or a tool.

Done when every line above has an answer from the person or a source they own, and you have listed for them what is still unknown. An unknown fact stays out of the prompt.

## 2. Fill the template

- Phone or any other voice agent: [`starter/instructions.md`](starter/instructions.md).
- Website or messaging chat: [`chat-instructions.md`](chat-instructions.md).

Replace every `<slot>` and delete the lines and sections the agent has no use for. `{{call_time}}` is where Heppu.dev fills in the date and time of the call. On another platform, put its own variable there, because a model has no clock. Before you change or cut the wording around the slots, read [`reasons.md`](reasons.md). Write in the language the owner can edit. Give fixed phrases in the customer's language.

Done when all of these hold:

- No `<` or `>` is left.
- Every tool in the text exists under exactly that name, and every tool the agent has is in the text.
- Each situation has one rule. Search the text for a second answer to "what if I do not know", "when do I ask for a yes" and "when do I hand over".
- Every fact can be traced to step 1.

## 3. Move what must hold out of the prompt

A model can misread its prompt or be talked out of it. Put these where it cannot skip them, in the tool or in the platform's limits:

- The question before anything is booked, ordered, moved, cancelled or paid. The first use of the tool is held back until the customer has answered.
- Highest amounts and number of uses.
- Checks that come first, such as verifying the caller.
- Bad values. The tool refuses past dates and incomplete phone numbers and says what is wrong.
- Things to say aloud. The tool returns the weekday, the date and the reference in a form that can be read out as it is.

Once a limit enforces a rule, the prompt only says how to talk about it. If nothing can hold the tool back, words have to do: the chat template has them under "Before you change anything", and for the phone template use the block "A yes without a limit" at the end of this file. Saving a request or a message needs no yes.

Done when every tool that books, orders, moves, cancels or takes money is held back or covered by those words, and the person knows which rules rest on words alone.

## 4. Test the seven cases

Most prompts work in the ordinary call and fail here. Write one test for each case that can happen to this agent:

1. The ordinary task, from the first words to the result.
2. A question whose answer is in no source. Ask about things customers would expect the business to have. If the agent makes up the same answer twice, get the fact from the person.
3. "Yes, but" at the moment of the yes.
4. A tool that fails.
5. A customer who asks for a person.
6. A customer who pushes against a rule.
7. By phone, a number given in pieces with one part corrected. In chat, two needs in one message.

Check actions by what the tools received. Check words with a person or a second model. Run each case at least twice on the model that will take the conversations. A stronger model in the test hides failures that the real one makes.

Done when every case passes twice in a row. Show the person any case that does not, with the transcript. If you cannot run the tests, write them anyway and tell the person that the agent is untested.

## 5. Repair one thing at a time

1. Read the whole conversation and find the first turn that went wrong. What follows is usually a result of it.
2. Name the cause: a missing fact, a missing or failing tool, two rules that disagree, a rule the agent broke, or a gap in the contract. A missing fact and a failing tool cannot be fixed with a rule.
3. Make one change for that cause. If the conversation shows several faults that do not depend on each other, take them one after the other, each with its own test. Prefer, in this order: add the fact, fix the tool, delete one of two rules, move the rule into a limit, sharpen the sentence that exists. Add a new rule last.
4. Add the failure as a test, without the customer's name, number or other details.
5. Run all the tests again. Keep the change only if the failure is gone and nothing else broke.

Done when the new test passes twice and the others still pass.

## A yes without a limit

Use this only when neither the platform nor the tool can hold an action back. It replaces the second and third line of "Booking and changing" in the phone template.

```text
These change something for the caller: <tool names>. For each one, follow this order every time:
1. Say what you are about to do with the final details: what, weekday, date, time and price or fee.
2. Ask in the caller's language whether you may go ahead, and stop.
3. Use the tool only if the next thing the caller says is a clear yes. If they ask something, add a condition or change a detail, deal with it and start again from 1.
Choosing a time is not a yes. Until the tool has succeeded, never say that something is reserved, booked or changed.
```
