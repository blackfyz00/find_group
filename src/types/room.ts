// types/room.ts

export interface Participant {
  id: string;
  name: string;
  avatar?: string;
  role: 'owner' | 'member';
}

export interface Budget {
  current: number;
  limit: number;
  currency: 'RUB' | 'USD' | 'EUR';
  period: {
    start: string; // ISO 8601
    end: string;
  };
}

export interface Room {
  id: string;
  title: string;
  budget: Budget;
  participants: Participant[];
}

export type MessageType = 'system' | 'user';

export interface Message {
  id: string;
  type: MessageType;
  content: string;
  timestamp: string; // ISO 8601
  sender_id?: string;
  is_current_user?: boolean;
  meta?: {
    icon?: string;
    expense?: {
      amount: number;
      category: string;
    };
  };
}

export interface RoomResponse {
  room: Room;
  messages: Message[];
  meta: {
    unread_count: number;
    last_updated: string;
  };
}