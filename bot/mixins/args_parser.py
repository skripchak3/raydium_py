import argparse

from solana.rpc.commitment import Commitment


class ArgsParser:

    def parse_args(self):
        parser = argparse.ArgumentParser(
            description="CLI tool to trade memes on Raydium V4."
        )

        # only this two is mandatory
        parser.add_argument(
            "--private-key",
            # required=True,
            type=str,
            help="PRIVATE_KEY for the application.",
        )
        # For API_KEY, you might want to allow the user to supply a value or fallback to an environment variable
        parser.add_argument(
            "--api-key",
            # required=True,
            type=str,
            help="API_KEY for the application.",
        )

        # default values
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=False,
            help="Enable DRY_RUN mode (default: False).",
        )
        parser.add_argument(
            "--open-browser",
            action="store_true",
            default=False,
            help="Enable OPEN_BROWSER (default: False).",
        )
        # parser.add_argument(
        #     "--multi-buy",
        #     action="store_true",
        #     default=False,
        #     help="Enable MULTI_BUY (default: False).",
        # )
        # parser.add_argument(
        #     "--n",
        #     type=int,
        #     default=1,
        #     help="N (default: 1).",
        # )
        parser.add_argument(
            "--beep",
            action="store_true",
            default=False,
            help="Enable BEEP (default: False).",
        )
        parser.add_argument(
            "--check",
            action="store_true",
            default=True,
            help="CHECK (default: True).",
        )
        parser.add_argument(
            "--min",
            type=float,
            default=1450.0,
            help="MIN (default: 1450.0).",
        )
        parser.add_argument(
            "--take-profit",
            type=float,
            default=5.0,
            help="TAKE PROFIT (default: 5.0).",
        )
        parser.add_argument(
            "--stop-loss",
            type=float,
            default=-30.0,
            help="STOP LOSS (default: -30.0).",
        )
        parser.add_argument(
            "--amount",
            type=float,
            default=0.05,
            help="AMOUNT (default: 0.05).",
        )
        parser.add_argument(
            "--buy-slippage",
            type=int,
            default=50,
            help="BUY_SLIPPAGE (default: 50).",
        )
        parser.add_argument(
            "--sell-slippage",
            type=int,
            default=99,
            help="SELL_SLIPPAGE (default: 99).",
        )
        parser.add_argument(
            "---gas-price",
            type=int,
            default=500_000,
            help="GAS_PRICE (default: 500_000).",
        )
        parser.add_argument(
            "--commitment",
            type=str,
            default="confirmed",
            help='COMMITMENT setting (default: "confirmed").',
        )
        parser.add_argument(
            "--pair-address-idx",
            type=int,
            default=2,
            help="PAIR_ADDRESS_IDX (default: 2).",
        )
        parser.add_argument(
            "--http-url",
            type=str,
            default="https://mainnet.helius-rpc.com/?api-key={api_key}",
            help='HTTP_URL (default: "https://mainnet.helius-rpc.com/?api-key={}")',
        )
        parser.add_argument(
            "--ws-url",
            type=str,
            default="wss://mainnet.helius-rpc.com/?api-key={api_key}",
            help='WS_URL (default: "wss://mainnet.helius-rpc.com/?api-key={}")',
        )

        parser.add_argument(
            "--timeout",
            type=float,
            default=90.0,
            help="Timeout in seconds for Mint/Freeze/LPBurned  (default: 90.0)",
        )
        parser.add_argument(
            "--max-tokens",
            type=int,
            default=1,
            help="Number of tokens to buy (default: 1)",
        )
        parser.add_argument(
            "--empty-pool",
            type=float,
            default=300.0,
            help="Empty pool threshold (default: 300 SOL)",
        )
        parser.add_argument(
            "--pair",
            type=str,
            default="",
            help="Pair address",
        )
        return parser.parse_args()
