"""Canonical WebSocket event name constants shared by handlers and tests."""

# Client -> Server
C_ROOM_JOIN = "room:join"
C_ROOM_LEAVE = "room:leave"
C_ROOM_READY = "room:ready"
C_GAME_START = "game:start"
C_GAME_PLACE_CARD = "game:place_card"
C_CHAT_MESSAGE = "chat:message"
C_HEARTBEAT = "heartbeat"

# Server -> Client
S_ROOM_JOINED = "room:joined"
S_ROOM_STATE = "room:state"
S_PLAYER_JOINED = "room:player_joined"
S_PLAYER_LEFT = "room:player_left"
S_PLAYER_READY = "room:player_ready"
S_GAME_STARTED = "game:started"
S_TURN_START = "game:turn_start"
S_CARD_PLACED = "game:card_placed"
S_GAME_ENDED = "game:ended"
S_CHAT_MESSAGE = "chat:message"
S_ERROR = "error"
S_PONG = "pong"
