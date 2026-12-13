def get_choice(prompt, options):
    """Display numbered choices and return the selected option number."""
    options = tuple(options)
    print(prompt)
    for number, option in enumerate(options, start=1):
        label = option.replace("_", " ").capitalize()
        print(f"{number}. {label}")

    while True:
        choice = input(f"Enter a number from 1 to {len(options)}: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return int(choice)
        print(f"Please enter a number from 1 to {len(options)}.")


def choose_and_react(prompt, choices):
    """Show a choice's story reaction and return its key and story points."""
    keys = tuple(choices)
    choice = keys[get_choice(prompt, keys) - 1]
    reaction, clues, danger = choices[choice]
    print(f"\n{reaction}\n")
    return choice, clues, danger


def resolve_combat(opponent, companion):
    """Resolve a short tactical fight using a simple counter-strategy."""
    tactics = ("strike", "guard", "feint")
    counters = {"strike": "guard", "guard": "feint", "feint": "strike"}
    winning_moves = {
        ("strike", "feint"),
        ("guard", "strike"),
        ("feint", "guard"),
    }
    history = []
    health = 3
    wins = 0
    losses = 0
    companion_threats = 0
    companion_lost = False

    print(
        f"\nA fight breaks out with {opponent}! You have 3 health points. "
        "Strike beats feint, feint beats guard, and guard beats strike."
    )
    print(
        f"{opponent} studies your past moves and counters your most-used tactic. "
        "Vary your strategy. Protecting your companion acts as guard and shields it "
        "if you lose that round."
    )

    for round_number in range(1, 4):
        if round_number == 1 or not history:
            enemy_move = "strike"
            print(f"\nRound {round_number}: {opponent} opens with a strike.")
        else:
            most_used = max(tactics, key=history.count)
            enemy_move = counters[most_used]
            print(
                f"\nRound {round_number}: {opponent} has noticed your "
                f"{most_used} tactic and counters with {enemy_move}."
            )

        response = get_choice(
            "Choose your response:",
            (
                "Strike (beats feint)",
                "Guard (beats strike)",
                "Feint (beats guard)",
                f"Protect {companion}",
            ),
        )
        protects_companion = response == 4
        player_move = tactics[response - 1] if response < 4 else "guard"
        history.append(player_move)

        if player_move == enemy_move:
            print("Your moves meet evenly. Neither side gains ground.")
        elif (player_move, enemy_move) in winning_moves:
            wins += 1
            print(
                f"Your {player_move} outmaneuvers {opponent}'s {enemy_move}. "
                "You gain the advantage."
            )
        else:
            losses += 1
            health -= 1
            print(
                f"{opponent}'s {enemy_move} catches your {player_move}. "
                f"You are wounded; health is now {health}/3."
            )
            if not protects_companion:
                companion_threats += 1
                if companion_threats >= 2 and not companion_lost:
                    companion_lost = True
                    print(
                        f"In the confusion, {companion} is separated from you "
                        "and disappears into the danger."
                    )

        if health <= 0:
            print("Your wounds are fatal. Your character's story ends here.")
            return {
                "survived": False,
                "wounded": True,
                "companion_lost": companion_lost,
                "wins": wins,
                "losses": losses,
            }

    if wins >= 2:
        print(f"\nYou win the exchange, and {opponent} retreats.")
    elif losses >= 2:
        print(f"\n{opponent} wins the exchange and escapes while you recover.")
    else:
        print(f"\nThe fight ends in a tense standoff with {opponent}.")

    return {
        "survived": True,
        "wounded": health < 3,
        "companion_lost": companion_lost,
        "wins": wins,
        "losses": losses,
    }


def tell_ending(clues, danger, endings):
    if danger >= 4:
        print(f"\n{endings['peril']}")
    elif clues >= 3:
        print(f"\n{endings['clear']}")
    else:
        print(f"\n{endings['uncertain']}")


def report_combat_aftermath(result, companion):
    if result["wounded"]:
        print("You survive, but your wounds will slow you on the road ahead.")
    if result["companion_lost"]:
        print(f"{companion} is missing. Finding them becomes your next urgent goal.")


def play_ashenhall_story():
    print("\nHOUSE ASHENHALL: THE VANISHED DRAGON")
    print('Motto: "Dawn is forged in flame."')
    print(
        "At dawn, the roost is empty. A scorched royal seal lies beside the "
        "dragon's broken chain, and the queen's messenger insists the matter "
        "must stay secret."
    )
    clues = 0
    danger = 0

    choice, gained_clues, gained_danger = choose_and_react(
        "Where do you begin?",
        {
            "cliffs": (
                "You follow black scales along the cliff path. The trail leads "
                "toward a watchtower, but loose stones shift beneath your feet.",
                1,
                1,
            ),
            "keeper": (
                "The old roost keeper remembers hearing a second set of chains "
                "after midnight. He saw a rider wearing the queen's colors.",
                1,
                0,
            ),
            "court": (
                "You question the royal messenger. He grows pale, then warns "
                "that accusing anyone without proof could turn the court against you.",
                0,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("A distant roar rolls over the mountains. From the watchtower, a signal "
          "lantern answers with three short flashes.")
    choice, gained_clues, gained_danger = choose_and_react(
        "How do you investigate the signal?",
        {
            "climb": (
                "You climb the narrow stair. At the top, you find a torn glove "
                "embroidered with the royal crest - and fresh claw marks on the door.",
                1,
                1,
            ),
            "scout": (
                "You send a trusted scout around the ridge. They return with "
                "a scrap of map showing a hidden ravine below the tower.",
                1,
                0,
            ),
            "wait": (
                "You stay behind cover. A hooded figure appears, leaves a bundle "
                "by the tower, and vanishes into the fog before you can follow.",
                0,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("The bundle contains a message: 'Bring the dragon to the old bridge "
          "before moonrise, or the border villages will burn.'")
    choice, gained_clues, gained_danger = choose_and_react(
        "What is your next move?",
        {
            "rescue": (
                "You reach the ravine and find the dragon tethered near the "
                "bridge. It recognizes your voice, but armed riders are closing in.",
                1,
                2,
            ),
            "queen": (
                "You bring the message to the queen. She orders the gates sealed "
                "and privately admits someone has been forging her commands.",
                1,
                0,
            ),
            "decoy": (
                "You send a false message and prepare a decoy roost. The plan "
                "buys time, though the real plotter may realize you are watching.",
                0,
                1,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    if choice in ("rescue", "decoy"):
        combat = resolve_combat("a masked royal rider", "the dragon")
        if not combat["survived"]:
            return
        danger += combat["losses"]
        report_combat_aftermath(combat, "The dragon")

    tell_ending(
        clues,
        danger,
        {
            "clear": "Your evidence exposes the forged orders. The queen "
            "entrusts you with finding the dragon and bringing the plotters to justice.",
            "peril": "You reach the dragon, but the riders spring their trap. "
            "You escape with your life; the dragon's fate remains unknown.",
            "uncertain": "The immediate danger passes, but the culprit is still "
            "hidden among the royal household. The dragon's trail continues.",
        },
    )


def play_snowmere_story():
    print("\nHOUSE SNOWMERE: THE WINTER SPY")
    print('Motto: "We hear what the storm hides."')
    print(
        "On the night before a blizzard, your dire wolf growls at the sealed "
        "north gate. Beneath the snow, you find footprints leading toward the "
        "keep - though none lead back out."
    )
    clues = 0
    danger = 0

    choice, gained_clues, gained_danger = choose_and_react(
        "How do you respond?",
        {
            "tracks": (
                "You follow the prints into the pines. One set changes direction "
                "too sharply to be human; something is circling behind you.",
                1,
                1,
            ),
            "commander": (
                "You alert the commander. She quietly doubles the gate watch, "
                "but asks you to bring proof before she accuses a house guard.",
                0,
                0,
            ),
            "wolf": (
                "You trust your wolf and let it lead. It uncovers a concealed "
                "iron key half-buried beside a trail marker.",
                1,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("A bell rings inside the keep - the signal used only when the gate "
          "watch changes. Your wolf's ears lift; the signal came early.")
    choice, gained_clues, gained_danger = choose_and_react(
        "Where do you look next?",
        {
            "records": (
                "The watch ledger has been altered. A guard scheduled outside "
                "the walls was actually assigned to the queen's private rooms.",
                1,
                0,
            ),
            "courier": (
                "You corner a courier at the stable. He drops a sealed letter "
                "and bolts into the snow, leaving you footprints to follow.",
                1,
                1,
            ),
            "battlements": (
                "You take position on the wall. A dark shape moves below, "
                "then a crossbow bolt strikes the stone beside you.",
                0,
                1,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("The letter describes a plan to open the north gate during the "
          "blizzard. Its final line is signed with the commander's personal mark.")
    choice, gained_clues, gained_danger = choose_and_react(
        "How do you protect the keep?",
        {
            "council": (
                "You present the letter before the council. The commander denies "
                "writing it, and every guard reaches for a weapon.",
                1,
                1,
            ),
            "replace": (
                "You quietly replace the gate orders. The plotters arrive to find "
                "the passage watched by your wolf and a ring of scouts.",
                1,
                0,
            ),
            "queen": (
                "You escort the queen to the inner hall. A servant slips away "
                "through a side door as the storm begins to howl.",
                0,
                1,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    if choice in ("council", "queen"):
        combat = resolve_combat("a fleeing gate infiltrator", "your dire wolf")
        if not combat["survived"]:
            return
        danger += combat["losses"]
        report_combat_aftermath(combat, "Your dire wolf")

    tell_ending(
        clues,
        danger,
        {
            "clear": "The gate stays shut, and your proof reveals the forged "
            "orders. The commander is cleared, but the fleeing plotter is still at large.",
            "peril": "The keep survives the night, but the spy escapes in the "
            "blizzard. The old watchtower may hold the next clue.",
            "uncertain": "The gate remains closed for now. Suspicion divides the "
            "guards, and the identity of the spy is still uncertain.",
        },
    )


def play_vellumreach_story():
    print("\nHOUSE VELLUMREACH: THE GREEN FLAME")
    print('Motto: "Truth outlasts the spark."')
    print(
        "A green glow leaks from House Vellumreach's locked fire-store. At the "
        "same moment, an envoy arrives claiming the queen has ordered the "
        "volatile alchemical fire moved before sunrise."
    )
    clues = 0
    danger = 0

    choice, gained_clues, gained_danger = choose_and_react(
        "What do you do first?",
        {
            "inspect": (
                "You inspect the storehouse seal. It is intact, but a second "
                "keyhole has been cut into the lock from the inside.",
                1,
                1,
            ),
            "envoy": (
                "You question the envoy about the royal order. He knows the "
                "queen's private cipher, yet his wax seal is the wrong color.",
                1,
                0,
            ),
            "evacuate": (
                "You move nearby workers to safety. The green glow dims, then "
                "flares again behind the locked doors.",
                0,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("A clerk confesses that someone requested a copy of the storehouse "
          "keys. The request came from the royal treasury, where the queen's "
          "cousin controls the accounts.")
    choice, gained_clues, gained_danger = choose_and_react(
        "How do you follow the lead?",
        {
            "ledger": (
                "You search the account books and find payments to a masked "
                "courier. The latest payment was made this morning.",
                1,
                0,
            ),
            "envoy": (
                "You invite the envoy to a private meeting. He admits the order "
                "is false, then asks you to help him escape the city.",
                1,
                1,
            ),
            "storehouse": (
                "You approach the storehouse again. A hairline crack now glows "
                "between the stones, and the guards begin to cough.",
                0,
                1,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("A royal courier arrives with a second order: transfer the fire to "
          "the market square. The handwriting matches the queen's, but the "
          "courier refuses to meet your eyes.")
    choice, gained_clues, gained_danger = choose_and_react(
        "What is your final decision?",
        {
            "expose": (
                "You read both orders aloud before the city council. The courier "
                "tries to flee, and the treasury doors slam shut behind him.",
                1,
                1,
            ),
            "seal": (
                "You seal the storehouse and send the workers to safety. The "
                "glow fades, but a key is missing from the guard captain's ring.",
                1,
                0,
            ),
            "deal": (
                "You pretend to accept the order and follow the courier. He leads "
                "you beneath the palace, where a hidden furnace is already burning.",
                1,
                2,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    if choice in ("expose", "deal"):
        combat = resolve_combat("a palace guard", "your pack horse")
        if not combat["survived"]:
            return
        danger += combat["losses"]
        report_combat_aftermath(combat, "Your pack horse")

    tell_ending(
        clues,
        danger,
        {
            "clear": "You stop the transfer and expose the false orders. The "
            "queen takes control of the fire-store, but the treasury plot reaches "
            "farther than anyone expected.",
            "peril": "The fire is contained, but only after it scorches the "
            "underground passage. Someone escapes through the smoke with a copy "
            "of the storehouse key.",
            "uncertain": "The city is safe tonight, though the missing key and "
            "the forged royal orders leave a dangerous mystery unresolved.",
        },
    )


def play_ironvale_story():
    print("\nHOUSE IRONVALE: THE FALSE COMMAND")
    print('Motto: "One oath, one shield."')
    print(
        "House Ironvale's knights are ordered to defend the border town of "
        "Mereford. A sealed command from the king demands an immediate charge, "
        "but the rival army has not raised its banners."
    )
    clues = 0
    danger = 0

    choice, gained_clues, gained_danger = choose_and_react(
        "What is your first move?",
        {
            "gate": (
                "You lead the knights to the gate. The townspeople cheer, but "
                "you notice the royal seal on the command is slightly blurred.",
                1,
                1,
            ),
            "captain": (
                "You request a meeting with the rival captain. A white flag "
                "appears, then disappears before your messenger reaches it.",
                1,
                0,
            ),
            "scout": (
                "You send scouts along the ridge. They report the rival troops "
                "are carrying supplies, not siege ladders.",
                1,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("A wounded messenger arrives from the capital. The king never sent "
          "the charge order; the real royal seal is kept under lock.")
    choice, gained_clues, gained_danger = choose_and_react(
        "How will you verify the command?",
        {
            "scribe": (
                "The town scribe compares the seal to an old treaty. The wax "
                "contains black sand from the coastal foundry.",
                1,
                0,
            ),
            "pursue": (
                "You chase the commander's courier. He turns at the bridge and "
                "draws a sword, while someone cuts the rope behind him.",
                1,
                2,
            ),
            "parley": (
                "You send a peace offer across the field. The rival captain "
                "answers: 'We received the same order - to attack you.'",
                1,
                0,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    print("Both armies have been given false commands. As dusk falls, a bell "
          "rings from the empty watchtower between the forces.")
    choice, gained_clues, gained_danger = choose_and_react(
        "How do you prevent a battle?",
        {
            "tower": (
                "You climb the watchtower and find a signal mirror aimed at "
                "both camps. A shadow moves on the stairs below you.",
                1,
                1,
            ),
            "alliance": (
                "You and the rival captain exchange orders in front of witnesses. "
                "The matching forged handwriting proves someone wants war.",
                1,
                0,
            ),
            "duel": (
                "You accept the rival champion's challenge, hoping to buy time. "
                "Steel rings across the field as both armies watch in silence.",
                0,
                2,
            ),
        },
    )
    clues += gained_clues
    danger += gained_danger

    if choice in ("tower", "duel"):
        combat = resolve_combat("the rival champion", "your warhorse")
        if not combat["survived"]:
            return
        danger += combat["losses"]
        report_combat_aftermath(combat, "Your warhorse")

    tell_ending(
        clues,
        danger,
        {
            "clear": "The armies lower their weapons, and your evidence traces "
            "the false orders to the coastal foundry. Mereford is spared, but "
            "the mastermind remains unknown.",
            "peril": "The clash is stopped, though not before the watchtower "
            "catches fire. In the confusion, the courier vanishes toward the coast.",
            "uncertain": "Your actions delay the battle until morning. Both sides "
            "agree to wait, but no one knows who will give the next command.",
        },
    )


def play_story():
    print("\nTHE CROWN OF ASHES")
    print("This is a choose-your-own-adventure story in an original fantasy world.")
    print(
        "The realm is in a dangerous state. A long drought has dried wells and "
        "ruined harvests, while political tensions between the Great Houses "
        "threaten to turn into open conflict."
    )
    print(
        "Rumors tell of a powerful coven of witches wielding otherworldly magic. "
        "No one knows who they are or where they practice their dark craft."
    )
    print(
        "Then the royal bells ring: King Ethental is dead. For thirty years, "
        "he ruled with peace and prosperity, but the first reports blame dark "
        "magic. No one knows whether the witches are responsible."
    )
    print(
        "With the king gone, the drought worsening, and suspicion spreading, "
        "your choices may decide the fate of the realm."
    )
    print(
        "Choose a Great House, then make three decisions in its unfolding "
        "scenario. Each choice changes what you learn and how much danger you face."
    )
    print(
        "In fights, strike beats feint, feint beats guard, and guard beats strike. "
        "Your opponent studies your most-used tactic and tries to counter it, so "
        "vary your moves. Numbers are used for every choice."
    )
    print("The world has dragons, dangerous alchemical fire, kings and queens,")
    print("court plots, dire wolves, knights, sword fights, and armies.")
    house = get_choice(
        "Choose your Great House:",
        (
            'House Ashenhall - dragon riders; "Dawn is forged in flame."',
            'House Snowmere - dire wolf scouts; "We hear what the storm hides."',
            'House Vellumreach - alchemical fire keepers; "Truth outlasts the spark."',
            'House Ironvale - steadfast knights; "One oath, one shield."',
        ),
    )
    if house == 1:
        play_ashenhall_story()
    elif house == 2:
        play_snowmere_story()
    elif house == 3:
        play_vellumreach_story()
    else:
        play_ironvale_story()


def main():
    while True:
        play_story()
        again = get_choice("\nWould you like to play again?", ("Play again", "Quit"))
        if again == 2:
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
