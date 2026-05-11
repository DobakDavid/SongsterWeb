// Must stay in sync with backend/app/websocket/events.py
export const WS_EVENTS = {
  // Client -> Server
  ROOM_JOIN: 'room:join',
  ROOM_LEAVE: 'room:leave',
  ROOM_READY: 'room:ready',
  GAME_START: 'game:start',
  GAME_PLACE_CARD: 'game:place_card',
  CHAT_MESSAGE: 'chat:message',
  HEARTBEAT: 'heartbeat',

  // Server -> Client
  ROOM_JOINED: 'room:joined',
  ROOM_STATE: 'room:state',
  PLAYER_JOINED: 'room:player_joined',
  PLAYER_LEFT: 'room:player_left',
  PLAYER_READY: 'room:player_ready',
  GAME_STARTED: 'game:started',
  TURN_START: 'game:turn_start',
  CARD_PLACED: 'game:card_placed',
  GAME_ENDED: 'game:ended',
  CHAT: 'chat:message',
  ERROR: 'error',
  PONG: 'pong',
} as const
