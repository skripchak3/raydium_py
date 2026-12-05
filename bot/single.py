import asyncio
import sys

import uvloop
from solders.solders import Pubkey

from base import RaydiumBot
from ops import Op
from raydium_py.utils.pool_utils import fetch_amm_v4_pool_keys


async def main():
    bot = RaydiumBot(dry_run=False, private_key=None)

    pair_address = "ATbaHSgykdS7covN4n3unZ8NEzLgu6XZXu8oEw6KBqc5"
    pair_address = "ACwdwE1hQVb4jP4LUT9c7gQuDJnznqD9V856jyfhDufS"
    if not pair_address:
        raise Exception("no pair address provided")

    pool_keys = fetch_amm_v4_pool_keys(bot.client, Pubkey.from_string(pair_address))

    if not pool_keys:
        print("No pool keys. Skipping...")
        return

    profit = 5

    try:
        await bot.watch_single(
            pool_keys=pool_keys,
            buy_amount_in_sol=0.01,
            sell_amount_in_percent=100,
            min_amount_in_sol=1450,
            take_profit=profit,
            stop_loss=-30.0,
            timeout=90.0,
            op=Op.BUY,
        )
    except KeyboardInterrupt:
        await bot.watch_single(
            pool_keys=pool_keys,
            buy_amount_in_sol=0.02,
            sell_amount_in_percent=100,
            min_amount_in_sol=1450,
            take_profit=profit,
            stop_loss=-30.0,
            timeout=90.0,
            op=Op.SELL,
        )


if __name__ == "__main__":
    uvloop.install()
    asyncio.run(main())
