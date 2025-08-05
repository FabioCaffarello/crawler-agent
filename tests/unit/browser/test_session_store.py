import unittest

from crawler_agent.browser.session.blocks import InteractionBlock
from crawler_agent.browser.session.store import InteractionBlockStore
from crawler_agent.browser.session.types import ActionType


def make_block(action_type=ActionType.CLICK, parent_id=None, ts=0.0):
    return InteractionBlock(
        action_type=action_type,
        action_metadata={"example": "data"},
        parent_id=parent_id,
        timestamp=ts,
    )


class TestInteractionBlockStore(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store = InteractionBlockStore()

    async def test_add_single_block(self):
        block = make_block(ActionType.GOTO, ts=1.0)
        await self.store.add_block(block)
        result = await self.store.get_block(block.id)
        self.assertIsNotNone(result)
        self.assertEqual(result.id, block.id)

    async def test_add_block_with_parent(self):
        root = make_block(ActionType.GOTO, ts=1.0)
        await self.store.add_block(root)
        child = make_block(ActionType.CLICK, parent_id=root.id, ts=2.0)
        await self.store.add_block(child)

        children = await self.store.get_children(root.id)
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].id, child.id)

    async def test_get_root_blocks(self):
        root1 = make_block(ActionType.GOTO, ts=1.0)
        root2 = make_block(ActionType.GOTO, ts=2.0)
        await self.store.add_block(root1)
        await self.store.add_block(root2)
        roots = await self.store.get_root_blocks()
        self.assertEqual(len(roots), 2)

    async def test_find_blocks_by_action(self):
        goto = make_block(ActionType.GOTO, ts=1.0)
        click1 = make_block(ActionType.CLICK, ts=2.0)
        click2 = make_block(ActionType.CLICK, ts=3.0)
        await self.store.add_block(goto)
        await self.store.add_block(click1)
        await self.store.add_block(click2)

        clicks = await self.store.find_blocks_by_action(ActionType.CLICK)
        self.assertEqual(len(clicks), 2)
        for c in clicks:
            self.assertEqual(c.action_type, ActionType.CLICK)

    async def test_get_last_block(self):
        b1 = make_block(ActionType.GOTO, ts=1.0)
        b2 = make_block(ActionType.CLICK, ts=5.0)
        b3 = make_block(ActionType.SCROLL, ts=3.0)
        await self.store.add_block(b1)
        await self.store.add_block(b2)
        await self.store.add_block(b3)
        last = await self.store.get_last_block()
        self.assertEqual(last.id, b2.id)

    async def test_path_from_root(self):
        root = make_block(ActionType.GOTO, ts=1.0)
        await self.store.add_block(root)
        middle = make_block(ActionType.CLICK, parent_id=root.id, ts=2.0)
        await self.store.add_block(middle)
        leaf = make_block(ActionType.SCROLL, parent_id=middle.id, ts=3.0)
        await self.store.add_block(leaf)

        path = await self.store.get_path_from_root(leaf.id)
        self.assertEqual(len(path), 3)
        self.assertEqual(path[0].id, root.id)
        self.assertEqual(path[-1].id, leaf.id)

    async def test_get_blocks(self):
        b1 = make_block(ActionType.GOTO, ts=1.0)
        b2 = make_block(ActionType.CLICK, ts=2.0)
        await self.store.add_block(b1)
        await self.store.add_block(b2)

        blocks = await self.store.get_blocks()
        self.assertEqual(len(blocks), 2)
        self.assertIn(b1, blocks)
        self.assertIn(b2, blocks)


if __name__ == "__main__":
    unittest.main()
