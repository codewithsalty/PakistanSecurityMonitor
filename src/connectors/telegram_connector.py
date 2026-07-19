#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Telegram Connector
Collects data from Telegram for threat analysis
"""

import os
import json
import time
import logging
import asyncio
import requests
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
from urllib.parse import urljoin

from base_connector import BaseConnector, ConnectorConfig, DataPoint

logger = logging.getLogger(__name__)

@dataclass
class TelegramConfig(ConnectorConfig):
    """Telegram-specific configuration"""
    bot_token: str = None
    api_id: str = None
    api_hash: str = None
    phone_number: str = None
    session_name: str = "dark_watch_session"
    max_messages: int = 100
    include_media: bool = False
    include_forwards: bool = True
    channels: List[str] = None
    keywords: List[str] = None
    
    def __post_init__(self):
        super().__post_init__()
        if self.channels is None:
            self.channels = []
        if self.keywords is None:
            self.keywords = [
                'threat', 'attack', 'hack', 'breach', 'vulnerability',
                'malware', 'phishing', 'scam', 'fraud', 'terrorism'
            ]

class TelegramConnector(BaseConnector):
    """
    Telegram connector for messaging platform monitoring
    Supports both Bot API and MTProto (Telethon)
    """
    
    def __init__(self, config: TelegramConfig):
        """Initialize Telegram connector"""
        
        super().__init__(config)
        self.config = config
        self.bot_api_url = "https://api.telegram.org"
        
        # Bot API setup
        if config.bot_token:
            self.bot_url = f"{self.bot_api_url}/bot{config.bot_token}"
        
        # MTProto client (optional)
        self.client = None
        self._setup_mtproto_client()
        
        logger.info("TelegramConnector initialized")
    
    def _setup_mtproto_client(self):
        """Setup MTProto client for advanced features"""
        
        try:
            # Try to import Telethon
            from telethon import TelegramClient
            from telethon.errors import SessionPasswordNeededError
            
            if self.config.api_id and self.config.api_hash:
                self.client = TelegramClient(
                    self.config.session_name,
                    self.config.api_id,
                    self.config.api_hash
                )
                logger.info("MTProto client setup successful")
            else:
                logger.info("MTProto credentials not provided, using Bot API only")
                
        except ImportError:
            logger.warning("Telethon not installed, MTProto features unavailable")
        except Exception as e:
            logger.warning(f"MTProto setup failed: {e}")
    
    def test_connection(self) -> bool:
        """Test connection to Telegram"""
        
        try:
            if self.config.bot_token:
                # Test Bot API
                url = f"{self.bot_url}/getMe"
                response = requests.get(url, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('ok'):
                        logger.info("Telegram Bot API connection successful")
                        return True
                    else:
                        logger.error(f"Bot API error: {data.get('description')}")
                        return False
                else:
                    logger.error(f"Bot API connection failed: {response.status_code}")
                    return False
            
            elif self.client:
                # Test MTProto
                async def test_mtproto():
                    try:
                        await self.client.connect()
                        if await self.client.is_user_authorized():
                            logger.info("Telegram MTProto connection successful")
                            return True
                        else:
                            logger.error("MTProto not authorized")
                            return False
                    except Exception as e:
                        logger.error(f"MTProto connection failed: {e}")
                        return False
                    finally:
                        await self.client.disconnect()
                
                return asyncio.run(test_mtproto())
            
            else:
                logger.error("No Telegram credentials provided")
                return False
                
        except Exception as e:
            logger.error(f"Telegram connection test failed: {e}")
            return False
    
    def collect_data(self, **kwargs) -> List[DataPoint]:
        """
        Collect data from Telegram
        
        Args:
            method: 'channel', 'group', 'search', 'updates'
            channel_username: Channel username (without @)
            chat_id: Chat ID
            limit: Number of messages to collect
            offset_id: Message ID to start from
            search_query: Search query
            
        Returns:
            List of DataPoint objects
        """
        
        method = kwargs.get('method', 'channel')
        limit = kwargs.get('limit', self.config.max_messages)
        
        try:
            if method == 'channel':
                return self._collect_channel(
                    kwargs.get('channel_username'),
                    kwargs.get('chat_id'),
                    limit,
                    kwargs.get('offset_id')
                )
            elif method == 'group':
                return self._collect_group(
                    kwargs.get('chat_id'),
                    limit,
                    kwargs.get('offset_id')
                )
            elif method == 'search':
                return self._collect_search(
                    kwargs.get('search_query', ''),
                    kwargs.get('chat_id'),
                    limit
                )
            elif method == 'updates':
                return self._collect_updates(limit)
            else:
                logger.error(f"Unknown collection method: {method}")
                return []
                
        except Exception as e:
            logger.error(f"Telegram data collection failed: {e}")
            return []
    
    def _collect_channel(self, channel_username: str = None, chat_id: str = None,
                        limit: int = 100, offset_id: int = None) -> List[DataPoint]:
        """Collect messages from a Telegram channel"""
        
        data_points = []
        
        try:
            if self.client:
                # Use MTProto for better access
                data_points = asyncio.run(self._collect_channel_mtproto(
                    channel_username, chat_id, limit, offset_id
                ))
            elif self.config.bot_token and chat_id:
                # Use Bot API (limited to public channels where bot is admin)
                data_points = self._collect_channel_bot_api(chat_id, limit, offset_id)
            else:
                logger.error("No suitable method available for channel collection")
            
        except Exception as e:
            logger.error(f"Channel collection failed: {e}")
        
        return data_points
    
    async def _collect_channel_mtproto(self, channel_username: str = None, 
                                     chat_id: str = None, limit: int = 100,
                                     offset_id: int = None) -> List[DataPoint]:
        """Collect channel messages using MTProto"""
        
        data_points = []
        
        try:
            from telethon.tl.functions.messages import GetHistoryRequest
            from telethon.tl.types import PeerChannel, InputPeerChannel
            
            await self.client.start(phone=self.config.phone_number)
            
            # Get channel entity
            if channel_username:
                entity = await self.client.get_entity(channel_username)
            elif chat_id:
                entity = await self.client.get_entity(int(chat_id))
            else:
                logger.error("Channel username or chat_id required")
                return []
            
            # Get messages
            messages = await self.client.get_messages(
                entity,
                limit=limit,
                offset_id=offset_id
            )
            
            # Process messages
            for message in messages:
                data_point = await self._parse_message_mtproto(message)
                if data_point:
                    data_points.append(data_point)
            
            logger.info(f"Collected {len(data_points)} messages from channel")
            
        except Exception as e:
            logger.error(f"MTProto channel collection failed: {e}")
        finally:
            if self.client.is_connected():
                await self.client.disconnect()
        
        return data_points
    
    def _collect_channel_bot_api(self, chat_id: str, limit: int = 100,
                                offset_id: int = None) -> List[DataPoint]:
        """Collect channel messages using Bot API"""
        
        data_points = []
        
        try:
            # Bot API has limited access to channel history
            # This method works only if bot is admin of the channel
            
            url = f"{self.bot_url}/getUpdates"
            params = {
                'limit': min(limit, 100),
                'timeout': 30
            }
            
            if offset_id:
                params['offset'] = offset_id
            
            response = requests.get(url, params=params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('ok'):
                    updates = data.get('result', [])
                    
                    for update in updates:
                        if 'channel_post' in update:
                            message = update['channel_post']
                            data_point = self._parse_message_bot_api(message)
                            if data_point:
                                data_points.append(data_point)
                        elif 'message' in update:
                            message = update['message']
                            # Check if it's from the target chat
                            if str(message.get('chat', {}).get('id')) == str(chat_id):
                                data_point = self._parse_message_bot_api(message)
                                if data_point:
                                    data_points.append(data_point)
                else:
                    logger.error(f"Bot API error: {data.get('description')}")
            else:
                logger.error(f"Bot API request failed: {response.status_code}")
            
        except Exception as e:
            logger.error(f"Bot API channel collection failed: {e}")
        
        return data_points
    
    def _collect_group(self, chat_id: str, limit: int = 100,
                      offset_id: int = None) -> List[DataPoint]:
        """Collect messages from a Telegram group"""
        
        # Similar to channel collection but for groups
        return self._collect_channel(chat_id=chat_id, limit=limit, offset_id=offset_id)
    
    def _collect_search(self, query: str, chat_id: str = None,
                       limit: int = 100) -> List[DataPoint]:
        """Search for messages in Telegram"""
        
        data_points = []
        
        try:
            if self.client:
                data_points = asyncio.run(self._search_mtproto(query, chat_id, limit))
            else:
                logger.warning("Search requires MTProto client")
            
        except Exception as e:
            logger.error(f"Search collection failed: {e}")
        
        return data_points
    
    async def _search_mtproto(self, query: str, chat_id: str = None,
                            limit: int = 100) -> List[DataPoint]:
        """Search messages using MTProto"""
        
        data_points = []
        
        try:
            from telethon.tl.functions.messages import SearchRequest
            from telethon.tl.types import InputMessagesFilterEmpty
            
            await self.client.start(phone=self.config.phone_number)
            
            # Search in specific chat or globally
            if chat_id:
                entity = await self.client.get_entity(int(chat_id))
                messages = await self.client.get_messages(
                    entity,
                    search=query,
                    limit=limit
                )
            else:
                # Global search (limited)
                messages = []
                for channel in self.config.channels:
                    try:
                        entity = await self.client.get_entity(channel)
                        channel_messages = await self.client.get_messages(
                            entity,
                            search=query,
                            limit=limit // len(self.config.channels)
                        )
                        messages.extend(channel_messages)
                    except Exception as e:
                        logger.warning(f"Failed to search in {channel}: {e}")
            
            # Process messages
            for message in messages:
                data_point = await self._parse_message_mtproto(message)
                if data_point:
                    data_points.append(data_point)
            
            logger.info(f"Found {len(data_points)} messages for query: '{query}'")
            
        except Exception as e:
            logger.error(f"MTProto search failed: {e}")
        finally:
            if self.client.is_connected():
                await self.client.disconnect()
        
        return data_points
    
    def _collect_updates(self, limit: int = 100) -> List[DataPoint]:
        """Collect recent updates using Bot API"""
        
        data_points = []
        
        try:
            if not self.config.bot_token:
                logger.error("Bot token required for updates collection")
                return []
            
            url = f"{self.bot_url}/getUpdates"
            params = {
                'limit': min(limit, 100),
                'timeout': 30
            }
            
            response = requests.get(url, params=params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('ok'):
                    updates = data.get('result', [])
                    
                    for update in updates:
                        # Process different types of updates
                        message = None
                        
                        if 'message' in update:
                            message = update['message']
                        elif 'channel_post' in update:
                            message = update['channel_post']
                        elif 'edited_message' in update:
                            message = update['edited_message']
                        elif 'edited_channel_post' in update:
                            message = update['edited_channel_post']
                        
                        if message:
                            data_point = self._parse_message_bot_api(message)
                            if data_point:
                                data_points.append(data_point)
                else:
                    logger.error(f"Bot API error: {data.get('description')}")
            else:
                logger.error(f"Updates request failed: {response.status_code}")
            
        except Exception as e:
            logger.error(f"Updates collection failed: {e}")
        
        return data_points
    
    async def _parse_message_mtproto(self, message) -> Optional[DataPoint]:
        """Parse MTProto message into DataPoint"""
        
        try:
            from telethon.tl.types import MessageMediaPhoto, MessageMediaDocument
            
            # Extract text
            text = message.message or ""
            
            if not text:
                return None
            
            # Get sender info
            sender = await message.get_sender()
            
            # Extract metadata
            metadata = {
                'message_id': message.id,
                'chat_id': message.chat_id,
                'sender_id': message.sender_id,
                'sender_username': getattr(sender, 'username', None),
                'sender_first_name': getattr(sender, 'first_name', None),
                'sender_last_name': getattr(sender, 'last_name', None),
                'is_bot': getattr(sender, 'bot', False),
                'is_verified': getattr(sender, 'verified', False),
                'views': getattr(message, 'views', 0),
                'forwards': getattr(message, 'forwards', 0),
                'replies': getattr(message.replies, 'replies', 0) if message.replies else 0,
                'edit_date': message.edit_date.isoformat() if message.edit_date else None,
                'is_reply': message.is_reply,
                'reply_to_msg_id': message.reply_to_msg_id,
                'via_bot_id': message.via_bot_id,
                'media_type': None,
                'content_type': 'message'
            }
            
            # Handle media
            if message.media:
                if isinstance(message.media, MessageMediaPhoto):
                    metadata['media_type'] = 'photo'
                elif isinstance(message.media, MessageMediaDocument):
                    metadata['media_type'] = 'document'
                else:
                    metadata['media_type'] = 'other'
            
            # Parse timestamp
            timestamp = message.date
            
            return DataPoint(
                text=text,
                source='telegram',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse MTProto message: {e}")
            return None
    
    def _parse_message_bot_api(self, message: Dict[str, Any]) -> Optional[DataPoint]:
        """Parse Bot API message into DataPoint"""
        
        try:
            # Extract text
            text = message.get('text') or message.get('caption', '')
            
            if not text:
                return None
            
            # Extract user/chat info
            from_user = message.get('from', {})
            chat = message.get('chat', {})
            
            # Extract metadata
            metadata = {
                'message_id': message.get('message_id'),
                'chat_id': chat.get('id'),
                'chat_type': chat.get('type'),
                'chat_title': chat.get('title'),
                'chat_username': chat.get('username'),
                'sender_id': from_user.get('id'),
                'sender_username': from_user.get('username'),
                'sender_first_name': from_user.get('first_name'),
                'sender_last_name': from_user.get('last_name'),
                'is_bot': from_user.get('is_bot', False),
                'language_code': from_user.get('language_code'),
                'edit_date': message.get('edit_date'),
                'reply_to_message': message.get('reply_to_message', {}).get('message_id'),
                'forward_from': message.get('forward_from', {}).get('id'),
                'forward_from_chat': message.get('forward_from_chat', {}).get('id'),
                'forward_date': message.get('forward_date'),
                'via_bot': message.get('via_bot', {}).get('username'),
                'media_group_id': message.get('media_group_id'),
                'content_type': 'message'
            }
            
            # Handle different message types
            if 'photo' in message:
                metadata['media_type'] = 'photo'
            elif 'video' in message:
                metadata['media_type'] = 'video'
            elif 'document' in message:
                metadata['media_type'] = 'document'
            elif 'audio' in message:
                metadata['media_type'] = 'audio'
            elif 'voice' in message:
                metadata['media_type'] = 'voice'
            elif 'sticker' in message:
                metadata['media_type'] = 'sticker'
            
            # Parse timestamp
            timestamp = datetime.fromtimestamp(message.get('date', time.time()))
            
            return DataPoint(
                text=text,
                source='telegram',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse Bot API message: {e}")
            return None

# Factory function
def create_telegram_connector(bot_token: str = None,
                            api_id: str = None,
                            api_hash: str = None,
                            phone_number: str = None,
                            rate_limit_delay: float = 1.0,
                            channels: List[str] = None) -> TelegramConnector:
    """
    Create Telegram connector with configuration
    
    Args:
        bot_token: Telegram Bot Token
        api_id: Telegram API ID
        api_hash: Telegram API Hash
        phone_number: Phone number for MTProto
        rate_limit_delay: Delay between requests
        channels: List of channels to monitor
        
    Returns:
        Configured TelegramConnector
    """
    
    config = TelegramConfig(
        bot_token=bot_token,
        api_id=api_id,
        api_hash=api_hash,
        phone_number=phone_number,
        rate_limit_delay=rate_limit_delay,
        channels=channels or []
    )
    
    return TelegramConnector(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Telegram Data Collector")
    parser.add_argument("--bot-token", help="Telegram Bot Token")
    parser.add_argument("--api-id", help="Telegram API ID")
    parser.add_argument("--api-hash", help="Telegram API Hash")
    parser.add_argument("--phone", help="Phone number for MTProto")
    parser.add_argument("--method", choices=['channel', 'group', 'search', 'updates'],
                       default='channel', help="Collection method")
    parser.add_argument("--channel", help="Channel username (without @)")
    parser.add_argument("--chat-id", help="Chat ID")
    parser.add_argument("--query", help="Search query")
    parser.add_argument("--limit", type=int, default=100, help="Number of messages to collect")
    parser.add_argument("--output", help="Output file for collected data")
    parser.add_argument("--test", action="store_true", help="Test connection only")
    
    args = parser.parse_args()
    
    # Create connector
    connector = create_telegram_connector(
        bot_token=args.bot_token,
        api_id=args.api_id,
        api_hash=args.api_hash,
        phone_number=args.phone
    )
    
    # Test connection
    if args.test:
        if connector.test_connection():
            print("✓ Telegram connection successful")
        else:
            print("✗ Telegram connection failed")
        exit()
    
    # Collect data
    print(f"Collecting data using method: {args.method}")
    
    kwargs = {
        'method': args.method,
        'limit': args.limit
    }
    
    if args.channel:
        kwargs['channel_username'] = args.channel
    
    if args.chat_id:
        kwargs['chat_id'] = args.chat_id
    
    if args.query:
        kwargs['search_query'] = args.query
    
    data_points = connector.collect_data(**kwargs)
    
    print(f"Collected {len(data_points)} items")
    
    # Save or display results
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            for dp in data_points:
                f.write(json.dumps({
                    'text': dp.text,
                    'source': dp.source,
                    'timestamp': dp.timestamp.isoformat(),
                    'metadata': dp.metadata
                }, ensure_ascii=False) + '\n')
        print(f"Data saved to {args.output}")
    else:
        # Display sample
        for i, dp in enumerate(data_points[:3]):
            print(f"\n--- Message {i+1} ---")
            print(f"Chat: {dp.metadata.get('chat_title', 'Unknown')}")
            print(f"Sender: {dp.metadata.get('sender_username', 'Unknown')}")
            print(f"Type: {dp.metadata.get('media_type', 'text')}")
            print(f"Text: {dp.text[:200]}{'...' if len(dp.text) > 200 else ''}")
            print(f"Time: {dp.timestamp}")