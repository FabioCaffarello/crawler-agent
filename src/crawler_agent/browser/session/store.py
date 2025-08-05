import asyncio
import json
import time
from collections import defaultdict
from typing import Dict, List, Optional

from crawler_agent.browser.session.blocks import InteractionBlock


class InteractionBlockStore:
    def __init__(self):
        self._blocks: Dict[str, InteractionBlock] = {}
        self._children: Dict[str, List[str]] = defaultdict(list)
        self._roots: List[str] = []
        self._lock = asyncio.Lock()

    async def add_block(self, block: InteractionBlock) -> None:
        async with self._lock:
            self._blocks[block.id] = block
            if block.parent_id:
                self._children[block.parent_id].append(block.id)
            else:
                self._roots.append(block.id)

    async def get_block(self, block_id: str) -> Optional[InteractionBlock]:
        async with self._lock:
            return self._blocks.get(block_id)

    async def get_children(self, block_id: str) -> List[InteractionBlock]:
        async with self._lock:
            return [
                self._blocks[child_id] for child_id in self._children.get(block_id, [])
            ]

    async def get_root_blocks(self) -> List[InteractionBlock]:
        async with self._lock:
            return [self._blocks[rid] for rid in self._roots]

    async def get_last_block(self) -> Optional[InteractionBlock]:
        async with self._lock:
            if not self._blocks:
                return None
            return sorted(self._blocks.values(), key=lambda b: b.timestamp)[-1]

    async def find_blocks_by_action(self, action_type: str) -> List[InteractionBlock]:
        async with self._lock:
            return [b for b in self._blocks.values() if b.action_type == action_type]

    async def get_path_from_root(self, block_id: str) -> List[InteractionBlock]:
        async with self._lock:
            path = []
            current = self._blocks.get(block_id)
            while current:
                path.append(current)
                current = self._blocks.get(current.parent_id)
            return list(reversed(path))

    async def get_blocks(self) -> List[InteractionBlock]:
        async with self._lock:
            return list(self._blocks.values())

    async def export_session(self) -> Dict[str, InteractionBlock]:
        async with self._lock:
            blocks = sorted(self._blocks.values(), key=lambda b: b.timestamp)
            serial = [json.loads(b.json()) for b in blocks]
            return json.dumps(
                {
                    "exported_at": time.time(),
                    "blocks": serial,
                },
                ensure_ascii=False,
                indent=2,
            )
