# Module 03 · The Queue Beneath the Waves

**Local models with Ollama and vLLM**  
The Kubernetes Adventures · Mohamed Ali Ghouma · 30:00

A story inspired by pages 7 and 8 of the Agentic DevOps Visual Handbook. Results and prices belong to this fictional case. They are illustrative.

## 00:35 · The Mailbox Below Midnight

Models and runtimes

**00:40 · Pip**  
Three little flashes underneath the ferry. There they go again. Sol, can you follow them down?

**00:48 · Sol**  
Kestrel can dive like a kingfisher. Coming back up is where I could use a little practice.

**00:56 · Rin**  
Fold those wings! There's a clock tower coming straight for us, and it's nearly midnight.

**01:05 · Sol**  
That minute hand just took the paint off my nose. Everybody still inside the boat?

**01:13 · Luma**  
Look at the clock face. Node Zero was a postal code! We've found the sunken sorting hall.

**01:21 · Pip**  
I know that blue envelope. I drew that crooked moon before I was brave enough to mail it.

**01:29 · Rin**  
The water's climbing the stairs. When it reaches that red stripe, the dispatch tunnel seals until morning.

**01:40 · Luma**  
Thirty urgent letters waiting for delivery. The machine that checks deadlines and destinations has lost its reader.

**01:49 · Sol**  
My sister could help from the ferry. I'll send her pictures of the labels and she can start sorting.

**01:58 · Pip**  
Those labels are private too! Nobody gave us permission to send copies outside this room.

**02:06 · Rin**  
Pip's right. We'll keep the letters sealed and do the work here on the postal computer.

**02:14 · Luma**  
There's a small language model on its drive. It learned patterns in text during training.

**02:22 · Pip**  
I can see the file. Why is it sitting there while our letters float past?

**02:29 · Luma**  
It needs a runtime. That's software that loads the model and carries out the calculations.

**02:38 · Sol**  
Like my waffle recipe and the cook who follows it. One of them definitely needs a haircut.

**02:47 · Rin**  
A request is one job we send to that software. The prompt tells the model what we want.

**02:56 · Pip**  
Crew, which part actually runs the trained model, the prompt or the runtime?

*Choose before reading on.* What runs the trained model?  
A. The prompt  
B. The runtime

**03:10 · Sol**  
The runtime does the work. The prompt might ask whether a delivery can wait until tomorrow.

**03:18 · Luma**  
First the text gets split into tokens. A token can be a word, part of one, or punctuation.

**03:27 · Rin**  
The model estimates which token could come next. One gets chosen, then the process repeats with that token included.

**03:39 · Pip**  
So a convincing answer could still be wrong. Who checks before a letter goes down the chute?

**03:47 · Rin**  
We do. The sorter can suggest a priority. The brass dispatch lever stays in my hand.

**03:56 · Sol**  
Then whose hand is that on the lever beside yours? It appears to have eight fingers.

**04:03 · Pip**  
That's an octopus, Sol. Give him your watch. He's been trying to tell us the time.

## 04:15 · Minnow One

A local Ollama trial

**04:20 · Sol**  
The octopus accepted my watch. Apparently that was a sale, because he gave me a clam.

**04:28 · Luma**  
Keep the change. I found Ollama on the postal computer. It can serve a model right here.

**04:36 · Rin**  
Check the destination before sending anything. Some software can also reach models hosted on other computers.

**04:46 · Luma**  
This request goes to the same machine. The model is already stored here and outside connections are blocked.

**04:56 · Pip**  
What about the computer keeping its own copies? There's a little printer under that desk.

**05:03 · Sol**  
Printer's unplugged. We checked the logging settings too. Only timings and anonymous counts go into our report.

**05:13 · Luma**  
Our model is called Qwen two point five, the half billion parameter version. Someone nicknamed it Minnow One.

**05:23 · Pip**  
Half a billion what? I thought you said this was going to be the little one.

**05:29 · Rin**  
Parameters are numbers learned during training. Some models have billions more. This one fits our little computer.

**05:40 · Sol**  
I found the license, the terms for using this particular model. Apache version two.

**05:47 · Rin**  
Good. We checked those terms for this use. Another model in the same family could have different terms.

**05:56 · Luma**  
This listing also advertises tools. That means the model can request actions through a compatible application.

**06:06 · Pip**  
Could it ask the machine to open a chute and send my letter off before we're ready?

**06:13 · Rin**  
It could write a request. We've connected no tools, so nothing it writes can move that lever.

**06:21 · Sol**  
I wish someone would explain that distinction to the octopus. He's just ordered himself another watch.

**06:30 · Luma**  
The program needs a model name and a prompt. I have the name. Who has a test label?

**06:38 · Pip**  
Crew, for our first trial, should I use a private letter or make up a pretend label?

*Choose before reading on.* What should our first input be?  
A. A made up label  
B. A private letter

**06:53 · Rin**  
Make one up. We can check the answer ourselves without revealing a single person's address.

**07:01 · Pip**  
Here's my prompt. Reply route now or hold. The tunnel closes at midnight. Deliver before midnight tonight.

**07:11 · Sol**  
The clock says eleven forty. I'd route it now. Let's see whether Minnow agrees.

**07:19 · Luma**  
Ollama sent back two words. Route now. The practice card goes into the silver tray.

**07:28 · Rin**  
One correct answer. Try another label that says hold until tomorrow afternoon. Keep the clock the same.

**07:37 · Pip**  
It said hold! Sol, look at that little fish swimming around the edge of the screen.

**07:44 · Sol**  
That's a real fish. The bottom drawer is full of water. We need to move this desk.

## 07:55 · The Drawer Full of Sea

Context and memory

**08:00 · Sol**  
Lift on three. One, two, I have seriously underestimated the weight of the postal service.

**08:07 · Rin**  
Slide it onto the dry platform. Pip, get the fish out of the stationery drawer.

**08:14 · Pip**  
He's back with his family. Why is Minnow taking so long with this practice card?

**08:21 · Luma**  
I included a whole chapter of harbor history. I wanted to explain why the tunnel closes.

**08:30 · Sol**  
You sent it fourteen pages about the invention of waterproof socks? That mystery was solved years ago.

**08:37 · Rin**  
The context window is how many tokens the model can consider together. Our setting allows two thousand forty eight.

**08:47 · Pip**  
Does that include the question, the instructions, and the answer Minnow is about to give us?

**08:55 · Luma**  
Yes. Everything that goes into that window takes up space, even the formatting around our question.

**09:03 · Rin**  
Suppose the input takes two thousand tokens and we want room for sixty four more. We're sixteen over.

**09:13 · Sol**  
Something gets left behind, or the request fails. Please tell me the deadline didn't get chopped off.

**09:21 · Luma**  
The deadline is missing from this copy. I won't trust that answer. I'll prepare a shorter example.

**09:30 · Pip**  
Why does the memory gauge climb when you add words? The model file hasn't grown at all.

**09:37 · Rin**  
The file sits on storage. While the model runs, it needs working memory for its parameters and calculations.

**09:47 · Luma**  
Our processor uses system memory, called RAM. A graphics processor can use its own memory too.

**09:56 · Sol**  
So a regular processor, the CPU, can handle this little model all by itself?

**10:04 · Rin**  
It can. A graphics processor, or GPU, can speed things up if the software and hardware work together.

**10:15 · Luma**  
There's also a key and value cache. It keeps parts of earlier calculations for reuse while generating tokens.

**10:25 · Pip**  
Crew, what should we remove to save space, the delivery deadline or that long history of socks?

*Choose before reading on.* What can we drop from the prompt?  
A. The delivery deadline  
B. Unrelated history

**10:40 · Sol**  
Farewell, waterproof socks. Keep the deadline, the current time, and the instructions for choosing a tray.

**10:49 · Luma**  
Longer sequences generally need more cache space. Several requests running together can each need space of their own.

**11:00 · Rin**  
Long inputs can also increase latency. That's the time we wait for a response after asking.

**11:08 · Pip**  
The short version gave the right answer. The fish even managed to stay awake this time.

**11:16 · Sol**  
The water just passed the second stair. Can anyone tell me how fast this machine really is?

**11:23 · Rin**  
Get ten identical practice cards and a clock. Sol, you might have to negotiate with that octopus.

## 11:35 · A Clock With Eight Hands

Ten identical prompts

**11:40 · Sol**  
I've got my watch back. It cost me a clam and exclusive rights to the waffle recipe.

**11:47 · Pip**  
Ten copies of one made up label, exactly the same prompt. Why keep asking the same question?

**11:55 · Rin**  
We're measuring speed under repeatable conditions. Different questions could take different amounts of work to answer.

**12:04 · Luma**  
I recorded the exact model version, this computer, the context setting and the response limit.

**12:14 · Sol**  
One request at a time. I'll start the clock when each goes out and stop when the answer finishes.

**12:22 · Rin**  
Also mark when the first token appears. Seeing the answer begin can feel much faster than waiting for it all.

**12:30 · Pip**  
Then the whole wait from sending the request until the last piece arrives is our end to end time.

**12:39 · Luma**  
Correct. These are example timings from our postal hall. A different machine could give very different numbers.

**12:48 · Sol**  
First card, twelve seconds! I had time to regret selling that recipe and write a formal apology.

**12:58 · Rin**  
We started with the model unloaded. That first request paid the extra cost of loading it into memory.

**13:06 · Luma**  
That's a cold start. Now the model is still loaded, so our next run is warm.

**13:15 · Pip**  
Second card, two seconds. Third card, two again. Keep going, Sol. I'll catch them as they come.

**13:24 · Sol**  
Ten cards finished. Nine warm runs took two seconds each. That's eighteen seconds for those nine.

**13:32 · Rin**  
Add the twelve second cold run and we have thirty seconds of waiting across ten requests.

**13:40 · Pip**  
Crew, divide that total by ten. Is our mean wait two seconds or three seconds?

*Choose before reading on.* What is the mean wait?  
A. Three seconds  
B. Two seconds

**13:56 · Sol**  
Three seconds. Funny thing is, I never once saw the clock stop at three.

**14:02 · Luma**  
The median is the middle of the ordered results. Both middle times are two seconds, so that's our median.

**14:10 · Rin**  
Keep the cold time visible. Someone waiting for the first letter experiences every one of those twelve seconds.

**14:20 · Pip**  
I recorded memory before starting and the highest reading during the runs. Both go beside the timings.

**14:28 · Sol**  
Repeated prompts can benefit from cached work. We should try different labels before promising anything to the ferry.

**14:37 · Luma**  
Ten correct decisions from one sender on our practice prompt. A perfect run under these very narrow conditions.

**14:47 · Pip**  
Four brass slots just opened at once. Each one wants an answer before the tide reaches that stripe.

**14:55 · Sol**  
Thirty urgent letters are feeding into the slots! The second one is asking while the first is still waiting.

**15:03 · Rin**  
Hold dispatch. Our quiet little test just turned into a race, and the clock is already running.

## 15:15 · The Chairs That Never Empty

Continuous batching

**15:20 · Pip**  
Duck! Every chute in the ceiling just opened, and I just swallowed a birthday card.

**15:27 · Sol**  
Catch that sack before it hits the glass! There is an entire ocean on the other side.

**15:34 · Luma**  
Thirty urgent letters arrived together. We previously timed one request at a time.

**15:41 · Rin**  
Keep the envelopes sealed. Read only the routing labels. Sol, find the old sorting engine.

**15:51 · Sol**  
Found it. Four brass slots, four chairs, one wheel and a little sign inviting me to sit down.

**16:00 · Pip**  
Those chairs are for letters! Get up before it stamps your trousers and sends you to the lighthouse.

**16:09 · Luma**  
Look underneath. A local server running vLLM. It serves several requests together.

**16:17 · Rin**  
Let us try a miniature version with two chairs and three practice labels. Pip, turn the wheel.

**16:26 · Pip**  
A little postcard takes the first chair. A very long shipping label takes the second one.

**16:34 · Sol**  
The model builds each answer in pieces called tokens. In this game each turn gives both another piece.

**16:43 · Luma**  
Our postcard needs two pieces. The shipping label needs six. The third request waits in line.

**16:52 · Pip**  
Two turns already! The postcard is finished, but the shipping label has four pieces left to go.

**17:00 · Rin**  
Crew, can we seat another letter now, or must we wait for the long answer to finish?

*Choose before reading on.* When one short request finishes, what can happen next?  
A. Admit a waiting request  
B. Wait for every reply

**17:14 · Pip**  
Seat another letter! That third one only needs three turns. It could finish before the shipping label.

**17:23 · Luma**  
Exactly. With continuous batching, the server can change the group between steps when it has room.

**17:32 · Sol**  
Six turns total. Waiting for both original answers would take nine. Real servers also spend time reading prompts.

**17:41 · Pip**  
Why are the drawers behind me opening in such a funny order? Seven, then two, then eleven.

**17:49 · Luma**  
The model keeps earlier token calculations handy in what we call the key value cache.

**17:57 · Rin**  
Imagine each drawer holds calculations for four tokens. A request with nine tokens needs how many drawers?

**18:06 · Pip**  
Four twice makes eight. Then one more token, so three drawers with three spaces still empty.

**18:16 · Luma**  
Paged attention lets those blocks live apart. A map keeps their order straight while the answer grows.

**18:24 · Sol**  
Just like my socks. Different drawers, excellent system, only occasionally responsible for a missing left foot.

**18:34 · Rin**  
We still have a memory limit. Before trusting thirty urgent labels, let us race both setups fairly.

**18:43 · Pip**  
Make it quick. The tide just reached the window below the red stripe. Our finish line is getting closer.

## 18:55 · The Crooked Finish Line

Latency and throughput

**19:00 · Sol**  
Welcome to the underwater sorting championship, judged by Pip and a suspicious octopus.

**19:07 · Pip**  
Disqualified already. Your first machine has one letter and the other one has an entire bucket.

**19:14 · Rin**  
Excellent judge. Concurrency means how many requests are in progress together. Start both trials with four clients.

**19:25 · Luma**  
Ollama can also handle parallel requests with enough memory. Allow four and record the settings.

**19:34 · Sol**  
Same machine, one server at a time. Same model revision, matching precision and exactly the same practice labels.

**19:44 · Rin**  
Match the prompt format, context limit and answer length cap. Warm both servers before their timed trials.

**19:53 · Pip**  
Twelve labels per trial. Each time a client gets an answer, it takes the next waiting label.

**20:01 · Luma**  
In our imaginary race, Ollama finishes twelve requests in twelve seconds. No failures.

**20:10 · Sol**  
vLLM takes eight seconds for twelve answers. No failures either. Even the octopus looks impressed.

**20:20 · Rin**  
Crew, which measure tells us how many replies finish each second, throughput or time until the first token?

*Choose before reading on.* Which measurement tells us how many replies finish each second?  
A. First token latency  
B. Throughput

**20:36 · Pip**  
Throughput. Twelve divided by twelve gives one reply each second. Twelve divided by eight gives one and a half.

**20:46 · Sol**  
Why did the slower machine start answering while my screen was still blank?

**20:52 · Luma**  
Your first token arrived after one second on Ollama and two on the other server. That was one request.

**21:00 · Rin**  
Measure full latency too, from sending each request through receiving its final token. Count time spent waiting in line.

**21:10 · Pip**  
Six seconds for one reply! That feels long with water climbing past your nose.

**21:18 · Sol**  
Check our priority answers. Somebody could win by putting every letter in the wrong tray.

**21:26 · Luma**  
Both got eleven right. Both held an urgent ferry letter because it mentioned the old museum ferry.

**21:34 · Pip**  
My friend is working tonight! That museum ferry has a flowerpot growing out of its chimney.

**21:41 · Rin**  
A human checks every destination against the current directory. Hold ambiguous labels aside. Nobody gets dispatched automatically.

**21:51 · Sol**  
Our little race favors vLLM for this rush. I would keep Ollama for quiet experiments.

**22:00 · Luma**  
Repeat on your own hardware. Record peak memory, errors and slow replies. Twelve labels make a small sample.

**22:11 · Pip**  
What is that shiny red lever marked express? It just lit up beside the emergency door.

**22:17 · Sol**  
It offers to send everything outside. Somebody even painted the word free.

**22:23 · Rin**  
Hands off. These letters stay inside the hall. Let us find out what that lever really costs.

## 22:35 · The Price of Free

Local and remote costs

**22:40 · Pip**  
The paint is peeling. Underneath the word free it says free brass spoon with every annual contract.

**22:50 · Sol**  
I can see how that happened. Several major life decisions involved a free spoon.

**22:57 · Rin**  
Lock the lever. We can compare prices on paper while the local engine suggests routes for review.

**23:05 · Luma**  
Imagine a different job using public practice material. Compare equal accuracy and capacity at the same deadline.

**23:17 · Sol**  
Here is our pretend monthly ledger. Equipment costs two hundred forty euros and lasts twenty four months.

**23:26 · Pip**  
Ten euros each month for equipment. Even during winter when the harbor barely sends any letters.

**23:33 · Rin**  
Add ten euros for maintenance work and four for idle electricity and cooling. That makes twenty four fixed.

**23:42 · Luma**  
Running each job adds another cent for extra electricity and cooling. Watch that meter turn.

**23:49 · Sol**  
Through an outside interface called an API, we pay separately for input and output.

**23:58 · Pip**  
A thousand input tokens at one cent per thousand cost one cent. Even I can do that.

**24:06 · Luma**  
Five hundred output tokens at six cents per thousand cost three cents. Together that makes four cents.

**24:15 · Rin**  
Assume no extra provider fees or setup charges. Both options need the same review work, so it cancels.

**24:24 · Sol**  
Each local job saves three cents toward twenty four hundred cents of fixed costs. How many jobs cover that?

**24:33 · Pip**  
Eight hundred jobs! I divided by three and only had to borrow one tentacle from our judge.

**24:41 · Rin**  
Crew, at eight hundred jobs per month does either option cost less, or are they equal?

*Choose before reading on.* At eight hundred jobs, which option costs less in our example?  
A. The outside service  
B. They cost the same

**24:56 · Luma**  
Equal. Twenty four euros plus eight locally. Four cents times eight hundred remotely. Both cost thirty two euros.

**25:06 · Sol**  
At a hundred jobs, local costs twenty five euros. The outside bill would be just four euros.

**25:14 · Rin**  
At a thousand, local costs thirty four against forty, provided our machine still meets the deadline.

**25:23 · Pip**  
Nobody gets to peek at these letters. Even for two free spoons.

**25:29 · Luma**  
Agreed. Access limited to our crew, outgoing connections blocked, no private labels saved in the logs.

**25:41 · Sol**  
We checked the model license for this use. The sorter can suggest destinations but cannot operate the gates.

**25:49 · Rin**  
Keep that boundary. Put each approved letter through by hand. How many labels still need a decision?

**25:57 · Luma**  
Twenty nine cleared. The last label is wet and Minnow wants to hold it again.

**26:03 · Pip**  
That crooked moon stamp is mine. Please, Sol. My letter has somewhere very important to be.

## 26:15 · One More Place at the Table

The rescue

**26:20 · Sol**  
Careful with the corner. There is a second line under the salt. Can you remember what you wrote?

**26:26 · Pip**  
To the last ferry, the one that waits until every little light along the harbor has answered.

**26:35 · Rin**  
The directory has two ferries. One retired years ago. Sol, check the route and deadline.

**26:43 · Sol**  
My sister leaves from pier seven at midnight. Route now. Rin, pull that brass lever!

**26:54 · Luma**  
The tide shutter is closing. There is room underneath for one small envelope and absolutely no pilots.

**27:03 · Pip**  
Then give it here. I have spent my whole life being the right height for something.

**27:10 · Sol**  
I have your scarf. Reach a little farther. Now let go before the rollers take your fingers!

**27:18 · Pip**  
It went through! Wait, are those three lights coming toward us or am I seeing stars?

**27:26 · Luma**  
All thirty urgent deliveries confirmed. That last signal came from the night ferry. Your letter arrived.

**27:36 · Rin**  
Somebody on deck is unfolding a chair. Pip, what exactly was inside that envelope?

**27:44 · Pip**  
I invited her crew for breakfast after work. Nobody ever comes up to my lighthouse for waffles.

**27:52 · Pip**  
I thought if I asked and she said no, the empty chair would feel twice as empty.

**28:00 · Sol**  
Look again. She brought four chairs and a basket. Even the octopus brought his new waffle recipe.

**28:08 · Luma**  
I have counted four chairs for five guests. Fortunately I have spent my entire life hovering.

**28:16 · Rin**  
Before breakfast, one last favor. The next keeper needs a way to test this sorter safely.

**28:25 · Pip**  
Crew, should they record only the fastest reply, or measure time, memory and answer quality together?

*Choose before reading on.* What should a first local test measure?  
A. Time, memory and quality  
B. Only the fastest reply

**28:41 · Sol**  
All three. Start in an isolated lab with a small licensed model and a made up label.

**28:49 · Luma**  
Run the same prompt ten times. Record model name, context length, peak memory and each response time.

**28:58 · Rin**  
Mark the cold start separately. Check every answer against the right route before adding more simultaneous requests.

**29:08 · Pip**  
Ollama helped us try one label. vLLM kept the chairs moving when everybody arrived together.

**29:19 · Sol**  
A lamp keeper saved the last delivery. Wait, an extra sealed envelope in that basket?

**29:27 · Pip**  
That is no breakfast invitation. There is a little metal tool pressed against the paper.

**29:34 · Luma**  
The seal reads Model Context Protocol. Something inside is asking permission to connect to the harbor tools.

**29:43 · Rin**  
Nobody open it yet. If all thirty letters arrived, who slipped us number thirty one?

