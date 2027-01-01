# salad-pad.py
An amateur attempt at private-key encryption via chained anonymized hashes, with the goal of cryptographic security maybe far beyond each individual hash algorithm's security.

<ins>**Important**</ins>: Don't use this for serious purposes, unless you trust my very flimsy uninformed intuition about how strong this probably is.

### License
I'm putting this under CC0 (see LICENSE), meaning this *should* be in the public domain (to the extent that that's allowed in your jurisdiction). Do whatever you want with this code. Algorithms should belong to the world in my opinion. Just don't sue me over it, is all!

Also, speaking of, read the **Limitations** section of this README, it's important.

### Notice on AI
No generative AI was, or will be until such time as this notice has changed, knowingly used in the making of any part of this code project or the repository as a whole, including the README. The only capacity in which generative AI has or will ever (until this notice has changed) be knowingly used in any part of this code project or the repository as a whole is in AI summaries of search engine results, which are difficult to avoid reading, and, I must admit, often quite helpful for things like reminding me of core language features I've forgotten, informing what terms to investigate in the search results below, etc.. As of the start of 2027, my non-binding intent is for all the software and creative projects I make to rely solely on human expertise of myself or others, even if some of said human expertise may occasionally arise from the outputs of generative AI that I did not directly seek out.

Okay that's enough faux-legalese. Basically I want to make stuff for humans as a human ❤️ You can't *not* see AI stuff nowadays, and I won't go out of my way to stay completely "pure", but I'm not prompting anybody anything unless I'm doing work for somebody else who needs me to. No shade at AI or people who use it. It's just my choice, prompted by not really understanding the ethics of it well enough to be willing to dip my toes in. I've learned that not feeling unsure about whether I'm a good person is one of the biggest gifts I can give myself, and I fully deserve that gift ❤️ to the extent I can provide it.

## Usage

```
python salad-pad.py encrypt [optional: key] [optional: salt]
python salad-pad.py decrypt [optional: key]
```

Then follow instructions and submit your message for encryption/decryption via stdin. This will require sending EOF to your terminal afterward, to support multi-line messages, so look up how to do that on your own platform before using this script.

**Note**: If pasting a very long encrypted message, or if not wanting to bother with a manual EOF, you can also take input from a file by appending ` < [path/to/file]` to your terminal command. Honestly this just be the better way to use it, haha...

Output: The encrypted message (in base64), or the decrypted message (in plaintext).

<ins>**Important note**</ins>: The `salt` parameter is meant to let you make your messages a little more unique, just for fun, by specifying a salt for your key instead of just being boring and randomly generating it :) It also lets you keep the message size down a little, if you're just sending short little notes, since the salt is prepended in plaintext. But, be careful and don't abuse it — if you ever reuse a salt, both messages of yours that used it will be pretty much compromised. No need to re-share a new key or anything, unless maybe if P = NP and you're still using this for some reason. But if you don't have a great memory for it, it's better to just leave that parameter out and automatically generate the salt.

Or if you don't really care about security and just want to have a fun kinda-secret message generator, feel free to take this advice, and the rest of the advice below, with a grain of salt :)



## Limitations
### Epistemic uncertainty
I'm not a good cryptographer. This is my first attempt at making anything cryptography-related, and my knowledge about the subject is really really spotty. I wouldn't even be making this if I didn't have a good reason to make it, namely trying to make truly uncrackable secrets in an upcoming game project of mine that are meant for one specific person. If I fail, it is what it is, what matters is that I tried my best with what I know :) So it's not a generational debacle if I fail, and I'm willing to just put my best effort into this and go all-out within what I can learn over the course of making this, without going out of my way to learn more just yet.

That means that if you want to use this for serious cryptography purposes, get an expert to look at it first. Maybe two. And then please tell me what they say, because I'm curious :) But, really, don't use this for anything sensitive unless you trust me way, way, way too much. I have literally no idea even how *likely* it is that an algorithm that my best efforts to analyze it conclude it's secure actually is.


### Brute force
In practical terms, this is probably the most important *cryptographic* vulnerability here. The ease of sharing a private key in a truly secure way without errors (i.e. telling someone in person away from tech and having them remember it) is proportional to the ease of brute-forcing it :)

I've included 2^16 anonymized SHA-512 iterations before the actual salad encryption starts by default, simply to unavoidably waste CPU cycles, but this may not be enough to prevent targeted or quantum-enabled attacks if you pick a short key. So, if you're really concerned about that, figure out a way to share a key with the full 512 bits of entropy and you'll never be at risk of brute force. Barring, say, breakthroughs in fundamental physics that allow more efficient forms of quantum computing, at least.

Future versions, if there are any, might include a tuneable parameter for the number of iterations, stored in plaintext along with the salt, so you can set your desired level of brute force resistance. The most effective way to prevent brute force attacks though is just to use a 512-bit securely random key from the start.


### Key security
As with any private key system, your key needs to stay actually private if you want this to be as secure as it can be. Don't store it in plaintext in the source code file if you don't fully trust the computer system you're using this on to not have spyware combing through your files. Don't share it over text — if you're really fastidious don't share it in earshot of any electronic devices, otherwise a call over a trusted platform is probably okay. You can also share it via text over a trusted service using present-day public-key encryption if it isn't stored anywhere in transit, as long as you're confident these systems' algorithms aren't already compromised. Otherwise, your key is fair game for anyone with the resources to sift through enough data to find it.

In practice, though, probably nobody else ever ends up finding or using this little silly one-off project of mine, so you're likely protected a little by security through obscurity? Depends on how economically wide net attacks will be able to hit bespoke targets, though.


### P = NP
Finally, yeah, there's no getting around this one, short of *maybe* making an encryption algorithm that's provably O(n^log(n)) at best. How do you do that? I have no earthly idea. But suffice to say, reversing a key given a pad from this is in NP, so unless the algorithm to find the polynomial algorithm for that is galactic, you're a little screwed :(

Knowing that *this* problem is in NP, despite what I think are some extremely strong methods to counter sub-exponential-time algorithms existing, does make me a little more confident that either P ≠ NP or P = NP only galactically speaking. But what do I know...



## Principles
Firstly to mention: this section is *not* well-writted — I suck at technical writing about mathy topics. Don't read this unless you really really care about the cryptographic nitty-gritty behind the scenes, and are willing to slog through my shoddy attempts to explain. It's probably easier to just read the code at that point, honestly, even as script-y and not concerned with readability as it is.

### Salad encryption
The principle behind the encryption scheme salad-pad.py uses is what I'm unofficially calling "<ins>**salad encryption**</ins>", in analogy with "salad numbers" in googology (a subject I've had the misfortune of learning about from intersecting circles in the very past) — medleys of a bunch of pieces of the definitions of varying large numbers, which typically don't succeed in being meaningfully larger than the largest individual one. Unlike salad numbers, though, the analog in terms of cryptography is well-known and useful, but already named. So I'd add an extra clause to what I'm calling salad encryption, and define it as **mixing together a set of existing encryption algorithms in an input-dependent way, to make a combined algorithm stronger than the sum of its parts**. Any well-made superencryption is at least as strong as all its pieces put together, but with a well-mixed salad, we can do even better than that :)


### Anonymized hashes
Here, the key tool that makes this work is *anonymized hashing* — pairs or larger groups of hashing algorithms that produce partially indistinguishable results in bulk, and thus it's essentially impossible in bulk to tell which algorithm was used to produce a given hash without knowing the intended preimage, *even if* a method to distinguish the output of the *underlying* secure hashing algorithm from the output of others becomes known. In fact, this is a black box tool, and can work using pretty much any strong hashing algorithm, though weak hashing algorithms may open up angles of attack.

The baseline procedure for creating an anonymized hash, given a base secure hashing algorithm, is:
1. Create two N-bit hashes of the input, using different salts so that they are distinct (one salt can be null)
2. Seed a PRNG with one of the two hashes, and take N bits as output. With a good PRNG, this will retain no directly identifiable signs of being the output of a particular hash algorithm, but may potentially be reversed to obtain the initial seed, which could have identifiable signs
3. Seed another PRNG instance with the other hash, and use it to pseudorandomly shuffle the bits of the PRNG output from step 2.

At this point, the pseudorandom bit shuffle has lost an astronomical amount of the possible information an attacker could use to reverse the PRNG to obtain the initial seed hash. It is difficult for me to imagine there being any possible way to reconstruct it, apart from with pathological initial choices of PRNG and hashing algorithm, but I still might be wrong!


### Quantifying anonymity
So, why do we not just use the anonymized hash directly, if it's so hard to reverse-engineer?

Well, because — it's *maybe* possible there's some way to reverse-engineer it after all, with some absurdly arcane knowledge about the PRNG and secure hashing algorithm. And *maybe* it's possible that somebody could find a way to reverse-engineer this process with every known and widely used hashing algorithm, rendering this pointless. But, we can do better!

First, instead of using two hashes of the exact same input, with a salt on one, let's assume the input is another anonymized hash, split it into two pieces, and hash (one or) both of those pieces. If the underlying secure hashing algorithm turns out to have fatal vulnerabilities, two hashes of the same input (even salted) might as well be the exact same thing — i.e. the nondeterministic computational complexity of reversing an anonymized hash would be the same as of reversing the underlying secure hash, since once you hit upon a candidate reversal where the input hashes align, you know you've found the correct one. Instead using different pieces of an anonymized hash at base solves this first issue, *with* some other modifications we'll get into — now, there's no "checkpoint" at the end of reversing one anonymized hash where you know for sure you got the right result, since the hashes can't be matched up with each other. The best you can do is identifying that both candidate input hashes exhibit the signature of the base secure hashing algorithm.

Let's quantify what exactly that means by defining this "signature": the *signature* of a hashing algorithm for inputs of size N is simply the ratio of the number of possible inputs to the number of possible outputs — i.e. one minus the rate of hash collisions. This is to say, this is the optimal probability with which, given a preimage oracle, you can distinguish an output hash from a random sequence in polynomial time. For a perfect deterministic PRNG with a truly random input sequence, for example, the signature will be approximately 1 - 1/*e*. Simply put, the signature of a hashing algorithm is how recognizable its outputs are, but backwards: a lower signature means your outputs are in theory very recognizable, and a higher signature means your outputs are much harder to tell apart from random noise.

This is an important quantity to consider in trying to reverse an anonymized hash. Specifically, say you've got your preimage oracle for the underlying hashing algorithm, and you've nondeterministically happened upon a candidate pair of input hashes that both exhibit the signature of the underlying hashing algorithm and input structure (i.e. have N/2-bit preimages), and you want to know the chances of this being the actual pair of inputs used. These hashes take a space of 2^(N/2) possibilities (assuming the combination of PRNG and hashing algorithm isn't pathological — also, the 1 - 1/e factor on the full output space of the anonymized hash doesn't apply to a halved section of the bitstring) and — since the outputs fill a space of size 2^N — unless the N bit -> N bit signature of the hashing algorithm is less than 2^(-N/2), or N/2-bit inputs are more likely to collide than N-bit inputs, either of which suggest a very bad hashing algorithm, the density of collisions will be much less than 1 (again assuming the PRNG is sufficiently high quality and independent from the hashing algorithm) and the N/2 bit anonymized -> N bit signature will thus be approximately that 2^(-N/2). Which is to say, actually finding a pair of N/2-bit preimages that generate the observed anonymized hash is very telling. However, how likely is this to happen by random chance? Well, it's just the signature squared times the size of the input space — or, 1 - 1/*e*, under a first approximation that ignores the effects of iterating many anonymized hashes.


### Salad and metahash: a healthy lunch
What this is essentially saying is that the signature of this anonymized hash algorithm is almost exactly the same as the signature of a perfect PRNG, which is, well, ideal for these purposes for two reasons. First, in the parts of this input space that produce hash collisions, which will show up 1/*e* of the time, you cannot uniquely determine the preimage of a hash — so if you're doing a preimage search, your search tree will grow by a factor of more than 1 + 1/*e* (the exact number is somewhat important, but this lower bound is still okay for practical reasons, so I won't bother to calculate it). So if you iterate an anonymized hash N log(2)/log(1 + 1/*e*) times, even if someone managed to create a polynomial-time preimage oracle for the *anonymized* hash, a feat difficult to comprehend, that still wouldn't be enough to do better than brute force.

There's one really big issue with this idea, though. The first approximation I mentioned above doesn't hold, and your output space doesn't reduce by 1 - 1/*e* times after every anonymized hash. If it did, all possible keys would collapse into a single pad, which wouldn't be especially great for security. Instead, as more and more options disappear from the input space, fewer and fewer hash collisions occur. In most cryptographic applications, less hash collisions would seem like a good thing, but here we actually want them. At the same time, we can't allow too many over time that it degrades the pad quality — hence why it's good that the signature isn't higher — without doing something to boost it again. What we need is a way to reinject entropy back into the anonymized hashes, while still deriving that entropy from somewhere within the cryptosystem.

This is where the salad comes in to save the day :) Instead of using a single anonymized hash algorithm, we use two or more *different* ones, identical except for different underlying secure hash algorithms. This could be as simple as adding a salt to one of them, but I've chosen to use two completely different algorithms (SHA512 and SHA3-512) just for epistemic redundancy. And we *alternate* which one to use at (pseudo)random, based on the bits of a metahash — here, an anonymized hash of the initial key (anonymity isn't essential but it simplifies the analysis). Since the bits of the metahash are dependent on something far, far earlier in the construction process, and statistically pseudorandom, it's essentially impossible for an attacker to predict them in a way that outperforms a brute force attack on the entire cryptosystem. Instead, the only option is to try to analyze each anonymized hash to tell which algorithm it came from. And — *even with oracles for both anonymized hashes* — with a probability of (1 - 1/*e*)^2, or 40% of the time, you can't even do that. To make it worse, you're also getting hash collisions 40% of the time within at least one of the two algorithms. And this is before thinking about many inputs having 3 or more viable preimages, across both algorithms.

These values are still those first approximation estimates, but with the constant injections of entropy, the true values won't decrease too much further than that. I don't know enough to say for sure but my instinct is that entropy will be flowing in and out at the same rate, and so the attack search tree should expand by a factor of 2 at each iteration at steady state — so, exponential in the number of bits in a hash, just like a brute force search!

In essence, adding a metahash means that even equipped with preimage oracles for SHA512 and SHA3-512, and even equipped with extremely improbable preimage oracles for the SHA(3)-512 / Mersenne Twister / bit shuffle monstrosity I've created, there's no attack on this silly little script known as salad-pad.py that's more than a square root better than brute force, if I've done my thinking right, without finding absurd levels of simplifications to a fundamentally incredibly complex problem. I probably haven't done my thinking right. But it's cool to think about at least :)

And, on top of it all, remember that the entropy of the message itself is still a sizable issue — this is all about reverse-engineering a key from a pad, not a key from a message. If you never reuse a pad, i.e. use a different salt every time, message entropy will grant you even more difficulty to the problem, adding the structure of natural human language to the salad. Unless P = NP, in which case none of this is safe and we're all completely screwed, I sincerely apologize. Until somebody figures out how to make that O(n^log(n)) version of the pad generation algorithm, I guess...

Anyway, if you read this far, hi, and I appreciate you :) I hope you have as nice a day as you're able, no matter who or what you are and what's going on in your existence!
