# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1:the archieture consists of a chatpage and then an ai agent which replies the the question of the user. 
Modue 3a : the archieture consists of an  mcp client and server first the request goes to the mcp client and then the mcp server computes the tool and then returns the answer.
Module 3b: the architure consists of guardrail before the agent loop and langsmith for tracing and handling the ai loop.
Module 6: we built the eval architecture where we use scenarios,yaml to simulate what the real user will do. then test_eval.py runs the scenarios and test it.
2.Module 2: we know that the AI answer is right by verifying the citation whether they are correct or not.
Module 6: we verrify the answer of the ai by comparing with the scenario.yaml file and verifying the citations.
3.Module 3a: the agent is not allowed to input the user data and access the databases directly, it can only do 4 calls at max for computing and not more than that.
Module 5: the agent is not allowed to do create valid approval links it is enforced by using secret key.
Module 4:The agent is not allowed to approve the claims. It is implemented by doc strings and the functions so that no prompt injections can override it.
Module 3b: the agent is not allowed to make more than 4 ai calls. it is enforced with langsmith in agent.py.
4.Module 1: in this we will use exponential backoff and then after 3 retries return error message. If it is invalid or crosses the guardrails then we directly return invalid message
5.Module 1: the data is user's query and related context but not sensitive keys like API KEY which are in the .env file. Module 3a: the data that goes in the agent is the metadata through which agent_id is taken and it should.
6.Module 2: we used dictnary and array we used top k similarity algorithm based on cosine similarity.
Module 3b: we used graph data structure and it is used for maintaing the agent calls so that we can implement our guardrails.
Module 5: we used tuple to return the token.
Module 4: we used set data structure and it is used so that we can detect the duplicate claim detection.
7.Module 1:one answer costs 90 tokens and 1.8 sec to reply.
Module 2:one answer costed 1975 tokens and 16.2 sec to reply.
Module 3a: it will cost nothing as only tools are being called.
Module 3b: it needs 3 to 4 calls becaue it goes in loop to evaluate our query it requires to process the user's goal/task.
Module 6: the answer didn't cost anything cause it was ran in replay mode so no ai calls occured the time for the eval was 34 sec.
Module 4:one answer costed 1622 tokens and 1.2 sec to reply. 
8.Module 1: built  Gemini api call setup. we were given test cases and boilerplate codes and then we planned and then requirement verification and clarification then execution plan then coding and then testing. Module 2: we built RAG pipeline to give the context of the system to the Gemini so that it gives correct answers as per our requirements and context.
Module 3a: we built the mcp and tools for the agent so that it can answer user specific questions like "what is my meal limit?". we built two tools for the MCP. The user first queries the ai agent and ai agent on the basis of query decides which tool to use and then MCP server computes and sends the result to the ai agent and then the result is send to the user.
Module 3b: we built guardrail that checks staff IDs before any AI call. we worked by making different tools and ai agent returing the output. 
Module 4: we built how to decide the claim and file the claim. we built it by using ai to get the data from the bill and return to us then we verify on the basis of different rule and approve/reject the claim and then we send the result to ai which then frames the NLP response which we return to the user.
Module 5: we built the manager decision system. in this we did the changes in approvals.py in which we use HMAC signatures to verfiy the approval/ reject links with the key and then if any forgeries are done then the link is invalidated. the manager can then approve/ reject the claim and required changes will be done.
Module 6: we added two eval cases to scenarios.yaml to check scenarios then we test the scenarioes through test_eval.py and then all the responses are checked. the tets_eval was ran in replay mode so we checked the stored response.
