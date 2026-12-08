"""
Basic dungeon world: three connected rooms and two NPCs.

Idempotent: safe to run multiple times (checks for existing objects first).

Run with: evennia migrate, then evennia start.
Connect via localhost:4000 (MUD client) or localhost:4001 (web client).
"""

from evennia import create_object, search_object


def build_dungeon():
    """Create a small dungeon: entrance -> hall -> treasure room."""

    # Only build if not already present
    if search_object("Dungeon Entrance"):
        return

    # --- Rooms ---
    entrance = create_object("typeclasses.rooms.Room", key="Dungeon Entrance")
    entrance.attributes.add("desc", "You stand at the mouth of a dark dungeon. "
        "Torchlight flickers on damp stone walls. A musty smell hangs in the air.")

    hall = create_object("typeclasses.rooms.Room", key="Torchlit Hall")
    hall.attributes.add("desc", "A long hall lit by wall torches. Cobwebs hang "
        "between the ceiling beams. You hear dripping water somewhere ahead.")

    treasure_room = create_object("typeclasses.rooms.Room", key="Treasure Room")
    treasure_room.attributes.add("desc", "A small chamber with a stone pedestal. "
        "An old chest sits against the wall, its lid slightly ajar.")

    # --- Exits: stored inside each room, pointing at the next room ---
    north = create_object("typeclasses.exits.Exit", key="north", aliases="north",
        location=entrance, destination=hall)
    north.attributes.add("desc", "A passage leading north into the torchlit hall.")

    south = create_object("typeclasses.exits.Exit", key="south", aliases="south",
        location=hall, destination=entrance)
    south.attributes.add("desc", "A passage leading south back to the entrance.")

    north2 = create_object("typeclasses.exits.Exit", key="north", aliases="north",
        location=hall, destination=treasure_room)
    north2.attributes.add("desc", "A passage leading north into the treasure chamber.")

    south2 = create_object("typeclasses.exits.Exit", key="south", aliases="south",
        location=treasure_room, destination=hall)
    south2.attributes.add("desc", "A passage leading south back to the hall.")

    # --- NPCs ---
    guard = create_object("typeclasses.characters.Character", key="Dungeon Guard",
        location=entrance)
    guard.attributes.add("desc", "A grizzled guard in chainmail stands watch at "
        "the entrance.")

    master = create_object("typeclasses.characters.Character", key="Dungeon Master",
        location=treasure_room)
    master.attributes.add("desc", "An eccentric old master of the dungeon tends "
        "his treasure chest.")


# Build the dungeon when this module is loaded by the server at startup.
build_dungeon()