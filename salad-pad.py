#salad-pad.py, version 1, by Skye (23skye).
#
#A thrown-together toy attempt at a small but highly overkill private key encryption
# scheme, based on a medley of secure hashes and unsecure PRNGs
#
#If I accomplished what I was trying to do, this should be virtually unbreakable in
# any foreseeable future. But since I don't know barely anything real about cryptography,
# it's probably only really suitable for nonessential secret messages between friends :)
# For now, at least...

import hashlib as h
import random

import base64

hash_size = 512
hash_size_bytes = hash_size // 8
key = b"[your key goes here, if you'd like]"

#Pseudorandomizes a hash. Not cryptographically secure by itself, this is just Mersenne
# twister -- so *if* your hash function is identifiable based on its output, this won't
# by itself fix that
def destatisticalize(hash_in, seed_func):
    random.seed(seed_func(hash_in))
    #Toss the beginning of the sequence, don't know enough about Mersenne Twister to know
    # if this helps anything
    return random.randbytes(hash_size_bytes*16)[hash_size_bytes*15:]

def bit_sequence(byte_seq):
	return sum([[byte >> i & 0x1 for i in range(8)] for byte in byte_seq], [])
def create_byte(bits):
    return sum(map(lambda a, b: a << b, bits, range(8)))
def byte_sequence(bit_seq):
	return bytes(map(create_byte, map(lambda i: bit_seq[i:i+8], range(0, len(bit_seq), 8))))

def pseudorandom_bit_shuffle(byte_seq, seed):
    random.seed(seed)
    bit_seq = bit_sequence(byte_seq)
    random.shuffle(bit_seq) #*why* does python make there be no random permutation function that
                      # works well inline
    return byte_sequence(bit_seq)

#By combining the pseudorandomization with a bit shuffle that loses an obscene amount of
# information while maintaining pseudorandomness, we can create a way to more robustly
# anonymize a core hash algorithm from statistical identification of the algorithm used.
# I can't conclusively *show* that there's no easy way to reverse engineer things, but it
# seems like the kind of thing that would either be flat-out impossible outside of maybe
# very special inputs -- or light-years beyond any current capabilities, at least (barring
# the omnipresent threat of P = NP. Perhaps there's some workaround by figuring out a
# provably N ^ log(N) pad generator? I don't know)
def anonymized_hash(hash_in, hash_func, seed_func):
    return pseudorandom_bit_shuffle(destatisticalize(hash_func(hash_in[:hash_size_bytes // 2]), seed_func), seed_func(hash_func(hash_in[hash_size_bytes // 2:])))

def do_sha512(key):
    return h.sha512(key).digest()
def do_sha3_512(key):
    return h.sha3_512(key).digest()

#Secure-ish one-time pad function based on a philosophy I call *salad encryption*:
# Essentially, mixing and matching multiple different encryption methods in a complicated 
# enough way that it's an absurdly difficult if not impossible problem to tell what
# arrangement they're used in without knowing a private key, and even if it was known then
# every single encryption method would need a fatal vulnerability for the entire thing to
# be cracked
#
#I call it "secure-ish" because I don't know enough about cryptography to say whether
# there's flaws with the design. There's in my opinion a pretty good chance that this
# encryption is pretty much unbreakable, so the greatest risk within it in my assessment
# is epistemic, followed by the possibility of security holes in Python as a language.
# It's possible an expert would look at this scheme and agree with my assessment, or
# it's also very possible (if IMO less likely) that an expert would look at it and find
# about seven giant unfixable holes in the idea. So I'm not comfortable calling it
# properly "secure" un(til|less) an expert *does* look at it
#
#Regardless, it's more than enough for a nice little thing for secretly communicating with
# friends, mostly for fun :) If/when there's ever a need to do that
#
#Parameters:
# - key: private key, as a bytes object
# - length: length of the desired pad in bytes
def secureish_pad(key, length, print_messages = False):
    
    pad = b""
    currhash = key
    
    #Make sure both hashing algorithms get used on the initial key in an un-postdictable
    # way. Prevents even oracles for the anonymized hashes used here from allowing an
    # attack that's too much better than brute force
    metahash = bit_sequence(do_sha3_512(key))
    
    #Waste CPU cycles to eat brute force attacks. High overhead is a feature not a bug
    #Takes about 20s on my machine
    #Might still be vulnerable to future quantum-assisted brute forcing with memorably
    # sized keys, don't know enough to say. If you're concerned about that, just pick a
    # longer (or securely randomized) key
    if print_messages: print("\n\nBeginning anonymized hash iterations...\n")
    
    for i in range(0x010000):
        currhash = anonymized_hash(currhash, do_sha512, lambda b: do_sha512(b"1 saltine" + b))
        
        if print_messages and i and not (i & 0x0FFF):
            print(f"{i} iterations completed.")
    
    if print_messages: print("\nAnonymized hash iterations complete. Generating metahashed blocks...\n")
    
    for block in range((length + hash_size_bytes - 1) // hash_size_bytes):
        #Pseudo-randomize which hash functions are used based on another pair of secure
        # hashes to make it extremely annoying at worst and completely impossible at best
        # to crack the combined algorithm even if both individual algorithms are
        # completely cracked at some future point
        metahash2 = bit_sequence(anonymized_hash(currhash + currhash, do_sha3_512, lambda b: do_sha512(b"2 saltines" + b)))
        
        for i in range(hash_size):
            #(Probably) securely pseudorandomize the output hashes in order to prevent
            # identification of which hash was used, should such a thing be possible for
            # raw hashes in the future 
            currhash = anonymized_hash(currhash, do_sha512 if metahash[i] == metahash2[i] else do_sha3_512, lambda b: do_sha512(b"3 saltines" + b))
        pad += currhash
        
        if print_messages: print(f"block {block} completed.")
    
    return pad[:length]

def xor_bytes(b1, b2):
    return byte_sequence(list(map(lambda a, b: a == b, bit_sequence(b1), bit_sequence(b2))))

def encrypt_message(message, key, salt, print_messages = False):
    return salt + b"UUUU#UUUU" + xor_bytes(message, secureish_pad(do_sha512(salt + key), len(message), print_messages))

def decrypt_message(message, key, print_messages = False):
    salt, encrypted = message.split(b"UUUU#UUUU")
    return xor_bytes(encrypted, secureish_pad(do_sha512(salt + key), len(encrypted), print_messages))

def encrypt_message_base64(message, key, salt, print_messages = False):
    return base64.b64encode(encrypt_message(message, key, salt, print_messages))

def decrypt_message_base64(message, key, print_messages = False):
    return decrypt_message(base64.b64decode(message), key, print_messages)

if __name__ == "__main__":
    
    from sys import argv, stdin, exit
    
    if len(argv) > 2:
        key = bytes(argv[2], "utf8")
    
    salt = random.randbytes(hash_size_bytes)
    if len(argv) > 3:
        salt = bytes(argv[3], "utf8")
    
    print("\n\033[38;5;34m\033[1msalad-pad.py\033[0m, private-key encryption with heart \033[38;5;200m<3\033[0m and a side of leafy greens\n")
    
    if len(argv) == 1:
        print("""Setup:
Using \033[38;5;34msalad-pad.py\033[0m requires sharing a secret key with the desired
  future recipient of your messages, through a channel whose
  security you trust. The single best way to do this is to take a
  walk out in nature with this person, leave your phones behind,
  and just decide on it there. (Also recommended for other reasons
  :) Other methods include handing them a slip of paper, an audio/
  video call on a platform whose security practices you trust, or
  just treating the secret messages as a for-fun thing and sharing
  the key any way you want :) Also, sharing over public-key
  encrypted channels in a way that'll be promptly deleted is
  \033[3m*probably*\033[0m fine? For now...

As for choosing a key, longer is better? Short keys are vulnerable
  to brute-force attacks, but also the chances of anyone caring
  enough to brute-force it are pretty slim. I don't \033[3m*think*\033[0m a long
  key is necessary unless you're doing something likely to be
  directly targeted by somebody with lots of resources -- my guess
  is even short keys will slow down anybody trying to cast a wide
  net too much to make it worth their while. But probably don't take
  my word for it.

If you have a single shared key you're frequently using with this,
  and feel comfortable with the security of where you're storing
  this file, feel free to edit the \033[38;5;27m\033[1m\033[3mkey\033[0m variable to the key you'd
  like as your default. Otherwise, you should always specify your
  shared key as a command-line argument.

Note: an optional \033[36m\033[1m\033[3msalt\033[0m argument is provided. This is the salt
  to include with the initial hash of your key to ensure that every
  message uses a distinct pad. If you use the same salt twice, both
  messages will have highly reduced security, so don't abuse this --
  make sure whatever fun thingy you use for your salt isn't
  something you've already used before. By default, if you don't
  provide this optional argument, the program will simply randomize
  the salt, producing a confidently unique, if a little long, salt.
  If you want a very short message, provide a short salt, but just
  be cautious you don't reuse them (unless you just don't care :)

Usage:
  python salad-pad.py encrypt [optional: key] [optional: salt]
  python salad-pad.py decrypt [optional: key]

(And then submit message for encryption/decryption via stdin)
""")
        exit()
    
    if argv[1] == "encrypt":
        print("Copy-paste or type message here to be encrypted, then send EOF:\n")
    elif argv[1] == "decrypt":
    	print("Copy-paste encrypted message here (base64-encoded), then send EOF:\n")
    else:
        print(f"Invalid argument \"{argv[1]}\", please try again")
        exit()
    
    message = stdin.buffer.read()
    
    if argv[1] == "encrypt":
        print(f"\n\n\033[38;5;34mEncrypted message:\n\n\033[0m\033[1m{encrypt_message_base64(message, key, salt, True).decode("utf-8")}\033[0m\n")
    elif argv[1] == "decrypt":
        print(f"\n\n\033[38;5;34mDecrypted message:\n\n\033[0m\033[1m{decrypt_message_base64(message, key, True).decode("utf-8")}\033[0m\n")
