from googleapiclient.discovery import build
from datetime import datetime, timedelta
import os
from typing import List, Dict, Any
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        api_key = os.getenv('YOUTUBE_API_KEY')
        if not api_key:
            raise ValueError("YOUTUBE_API_KEY is required")
        self.youtube = build('youtube', 'v3', developerKey=api_key)
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def get_top_videos_for_topic(self, topic: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Legacy method - fetches videos for a general topic"""
        return await asyncio.get_event_loop().run_in_executor(
            self.executor, self._fetch_videos_sync, topic, max_results
        )
    
    async def get_videos_for_subtopic(self, main_topic: str, subtopic: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """
        Fetch top videos for a specific subtopic within a course
        Returns best 3 videos for the subtopic
        """
        return await asyncio.get_event_loop().run_in_executor(
            self.executor, self._fetch_subtopic_videos_sync, main_topic, subtopic, max_results
        )
    
    def _fetch_subtopic_videos_sync(self, main_topic: str, subtopic: str, max_results: int) -> List[Dict[str, Any]]:
        """Fetch videos specifically for a subtopic with multiple search strategies"""
        from datetime import timezone as tz
        
        # Try multiple search strategies with increasing broadness
        search_queries = [
            f"{subtopic} tutorial",  # Most specific
            f"{main_topic} {subtopic}",  # Topic + subtopic
            f"{subtopic} explained",  # Alternative phrasing
        ]
        
        published_after = (datetime.now(tz.utc) - timedelta(days=1095)).isoformat().replace('+00:00', 'Z')  # 3 years
        
        for search_query in search_queries:
            try:
                logger.info(f"Searching YouTube for: {search_query}")
                
                search_response = self.youtube.search().list(
                    q=search_query,
                    part='id,snippet',
                    maxResults=min(max_results * 4, 20),  # Get more to filter, but respect quotas
                    order='relevance',
                    type='video',
                    publishedAfter=published_after,
                    videoDuration='medium'
                ).execute()
                
                ids = [item['id']['videoId'] for item in search_response.get('items', [])]
                if not ids:
                    logger.warning(f"No videos found for query: {search_query}")
                    continue
                
                vids = self.youtube.videos().list(
                    part='statistics,snippet,contentDetails',
                    id=','.join(ids)
                ).execute().get('items', [])
                
                # Use filtering logic
                scored = self._score_and_filter_videos(vids)
                
                if scored:
                    # Return top N results
                    result = scored[:max_results]
                    logger.info(f"Found {len(result)} videos for query: {search_query}")
                    return result
                    
            except Exception as e:
                logger.error(f"Error fetching videos for query '{search_query}': {e}")
                continue
        
        logger.warning(f"No videos found after trying all search strategies for: {subtopic}")
        return []
    
    def _fetch_videos_sync(self, topic: str, max_results: int) -> List[Dict[str, Any]]:
        from datetime import timezone as tz
        
        # Add educational keywords to focus on tutorial/learning content
        educational_query = f"{topic} tutorial OR {topic} course OR learn {topic} OR {topic} explained"
        
        published_after = (datetime.now(tz.utc) - timedelta(days=730)).isoformat().replace('+00:00', 'Z')  # 2 years
        
        search_response = self.youtube.search().list(
            q=educational_query,
            part='id,snippet',
            maxResults=max_results,
            order='relevance',
            type='video',
            publishedAfter=published_after,
            videoDuration='medium',  # Filter out very short videos
            videoDefinition='high',
            videoCategoryId='27'  # Education category
        ).execute()
        
        ids = [item['id']['videoId'] for item in search_response.get('items', [])]
        if not ids:
            return []
        
        vids = self.youtube.videos().list(
            part='statistics,snippet,contentDetails',
            id=','.join(ids[:50])
        ).execute().get('items', [])
        
        scored = self._score_and_filter_videos(vids)
        return scored[:5]
    
    def _score_and_filter_videos(self, vids: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score and filter videos based on educational quality - more lenient"""
        from datetime import timezone as tz
        
        scored = []
        for v in vids:
            stats = v.get('statistics', {})
            snippet = v.get('snippet', {})
            
            # Get video details
            title = snippet.get('title', '').lower()
            description = snippet.get('description', '').lower()
            channel = snippet.get('channelTitle', '').lower()
            
            # Filter out non-educational content (more focused list)
            gaming_keywords = ['gameplay', 'gaming', 'minecraft', 'fortnite', 'roblox', 
                             'lets play', "let's play", 'playthrough']
            entertainment_keywords = ['reaction', 'prank', 'meme']
            
            # Skip if it's clearly gaming/entertainment
            if any(keyword in title for keyword in gaming_keywords):
                continue
            if any(keyword in title for keyword in entertainment_keywords):
                continue
            
            # Educational indicators (broader set)
            educational_keywords = ['tutorial', 'learn', 'course', 'guide', 'how to', 'explained',
                                   'introduction', 'beginner', 'programming', 'coding', 'development',
                                   'lesson', 'teach', 'training', 'demo', 'example', 'walkthrough']
            has_educational = any(keyword in title or keyword in description[:200] for keyword in educational_keywords)
            
            # More lenient thresholds
            like = int(stats.get('likeCount', 0))
            view = int(stats.get('viewCount', 0))
            
            # Lower threshold to include more videos
            if view < 100:  # Very low threshold
                continue
            
            # If it has explicit educational signals, be more lenient
            if has_educational and view < 500:
                continue
            
            pub = datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00'))
            days = (datetime.now(tz.utc) - pub).days
            recency = max(0, 1095 - days) / 1095  # 3 years window
            
            # Calculate engagement
            engagement = (like + int(stats.get('commentCount', 0))) / max(view, 1)
            
            # Boost score if it has strong educational signals
            educational_boost = 2.0 if has_educational else 1.0
            
            # Score formula favoring educational content
            score = (like * 0.3 + recency * 3000 * 0.3 + engagement * 300000 * 0.4) * educational_boost
            
            scored.append({
                'video_id': v['id'],
                'title': v['snippet']['title'],
                'description': v['snippet'].get('description', ''),
                'channel_title': v['snippet']['channelTitle'],
                'published_at': v['snippet']['publishedAt'],
                'thumbnail': v['snippet']['thumbnails']['high']['url'],
                'url': f"https://www.youtube.com/watch?v={v['id']}",
                'score': score,
                'views': view,
                'likes': like
            })
        
        scored.sort(key=lambda x: x['score'], reverse=True)
        return scored
