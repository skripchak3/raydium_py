import asyncio

from mixins.buyer import BuyParams
from mixins.seller import SellParams
from ops import Op
from raydium_py.utils.pool_utils import AmmV4PoolKeys


class SingleTokenWatcher:
    async def watch_single(
        self,
        pool_keys: AmmV4PoolKeys,
        buy_amount_in_sol: float,
        sell_amount_in_percent: float,
        min_amount_in_sol: float,
        take_profit: float,
        stop_loss: float,
        buy_slippage: int = 50,
        sell_slippage: int = 99,
        timeout: float = 90.0,
        op: Op = Op.CHECK,
    ):
        buy_params = BuyParams(
            sol_in=buy_amount_in_sol,
            slippage=buy_slippage,
            gas_config=self.gas_config,
        )
        sell_params = SellParams(
            percentage=sell_amount_in_percent,
            slippage=sell_slippage,
            gas_config=self.gas_config,
            initial_token_balance=0,
        )

        bought_price = None

        pool_state = None

        self.info(
            f"""Token address:
                    https://solscan.io/token/{pool_keys.token_address}"""
        )

        self.info(
            f"""Pair address:
                    https://photon-sol.tinyastro.io/en/lp/{pool_keys.pair_address}
                    https://dexscreener.com/solana/{pool_keys.pair_address}"""
        )
        self.info(
            f"""Me:
                    {self.me}
                    https://solscan.io/account/{self.me}"""
        )
        self.info("")
        i = 1

        abort = False
        number_of_tries_to_sell = 0
        max_number_of_tries_to_sell = 3
        while op != Op.EXIT:
            try:
                match op:
                    case Op.CHECK:
                        self.wait_till_check_all_with_timeout(
                            self.async_client,
                            pool_keys.token_address,
                            pool_keys.lp_token_address,
                            timeout=timeout,
                        )

                        if await self.check_all(
                            self.async_client,
                            pool_keys.token_address,
                            pool_keys.lp_token_address,
                        ):
                            op = Op.SHOULD_BUY
                        else:
                            op = Op.EXIT

                    case Op.SHOULD_BUY:
                        pool_state = self.get_pool_state(self.client, pool_keys)
                        # await self.macd()
                        self.info(f"POOL STATE: {pool_state}")
                        if pool_state.quote_reserve >= min_amount_in_sol:
                            self.info(
                                f"INITIAL RESERVES BASE {pool_state.base_reserve:_.{self.amount_precision}f}"
                            )
                            self.info(
                                f"INITIAL RESERVES QUOTE {pool_state.quote_reserve:_.{self.amount_precision}f}"
                            )
                            self.info(
                                f"INITIAL PRICE BASE {pool_state.base_price:.{self.price_precision}f}"
                            )
                            self.info(
                                f"INITIAL PRICE QUOTE {pool_state.quote_price:.{self.price_precision}f}"
                            )
                            op = Op.BUY
                        else:
                            self.info("Skiping...")
                            op = Op.EXIT

                    case Op.BUY:
                        if await self.buy(pool_keys, buy_params):
                            self.info(">>> BOUGHT")
                            pool_state = self.get_pool_state(self.client, pool_keys)
                            bought_price = pool_state.quote_price

                            self.bought_beeper()
                            self.open_browser(pool_keys.pair_address)
                            self.info(
                                f"Swapped {pool_keys.token_address} for {buy_amount_in_sol:.{self.amount_precision}} SOL at price {bought_price:.{self.price_precision}f} XXX/SOL"
                            )
                            op = Op.SHOULD_SELL
                        else:
                            op = Op.EXIT

                    case Op.SHOULD_SELL:
                        pool_state = self.get_pool_state(self.client, pool_keys)

                        if not pool_state:
                            self.info(
                                f"{pool_keys.token_address}  [------- SOL]  {{-.------------------}}  (---.--%/{take_profit:.{self.profit_precision}f}%)"
                            )
                            await asyncio.sleep(self.tick / 2)
                        else:
                            current_price = pool_state.quote_price
                            profit = (current_price / bought_price) * 100 - 100
                            profit = round(profit, self.profit_precision)

                            self.info(
                                f"#{i:03d} {pool_keys.token_address} [{pool_state.quote_reserve:7.2f} SOL]  {{{current_price:.{self.price_precision}f}}}  ({profit:.{self.profit_precision}f}%/{take_profit:.{self.profit_precision}f}%)"
                            )

                            if profit >= take_profit or profit <= stop_loss:
                                op = Op.SELL
                            elif pool_state.base_reserve <= self.empty_pool:
                                op = Op.EXIT
                            else:
                                await asyncio.sleep(self.tick)

                    case Op.SELL:
                        number_of_tries_to_sell += 1
                        self.info(f"Number of tries to sell: {number_of_tries_to_sell}")
                        if await self.sell(pool_keys, sell_params):
                            i += 1
                            number_of_tries_to_sell = 0
                            self.info("<<< SOLD")
                            pool_state = self.get_pool_state(self.client, pool_keys)
                            sold_price = pool_state.quote_price
                            self.sold_beeper()
                            self.info(
                                f"Swapped {pool_keys.token_address} for ~{buy_amount_in_sol:.{self.amount_precision}f} SOL at price {sold_price:.{self.price_precision}f} SOL/X!"
                            )

                            if pool_state.base_reserve <= self.empty_pool or abort:
                                op = Op.EXIT
                            else:
                                op = Op.BUY

                        if number_of_tries_to_sell >= max_number_of_tries_to_sell:
                            self.info(
                                f"Failed to sell {number_of_tries_to_sell} times. Saved as memories."
                            )
                            op = Op.EXIT

                    case Op.EXIT:
                        return
            except KeyboardInterrupt:
                self.info("HANDLE CTRL+C...")
                op = Op.SELL
                abort = True
            except asyncio.exceptions.CancelledError:
                self.info("HANDLE CANCEL...")
                op = Op.SELL
                abort = True
