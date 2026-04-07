// SPDX-License-Identifier: MIT
// SWC-107: Reentrancy in DEX-style token swap
pragma solidity ^0.8.0;

/**
 * @title TokenSwap
 * @notice A simplified DEX swap contract vulnerable to reentrancy.
 *         The swap function sends ETH to the user before updating
 *         the token reserve state, allowing re-entrant swaps at
 *         stale prices.
 */
contract TokenSwap {
    mapping(address => uint256) public tokenReserve;
    mapping(address => uint256) public ethReserve;
    mapping(address => mapping(address => uint256)) public userTokenBalance;

    event Swap(address indexed user, address indexed token, uint256 amountIn, uint256 amountOut);

    function addLiquidity(address token, uint256 tokenAmount) external payable {
        require(msg.value > 0 && tokenAmount > 0, "Invalid amounts");
        tokenReserve[token] += tokenAmount;
        ethReserve[token] += msg.value;
        userTokenBalance[token][msg.sender] += tokenAmount;
    }

    // VULNERABLE: Sends ETH before updating reserves (SWC-107)
    function swapTokensForETH(address token, uint256 tokenAmount) external {
        require(tokenReserve[token] > 0 && ethReserve[token] > 0, "No liquidity");
        require(userTokenBalance[token][msg.sender] >= tokenAmount, "Insufficient tokens");

        uint256 ethAmount = (tokenAmount * ethReserve[token]) / tokenReserve[token];
        require(ethAmount <= address(this).balance, "Insufficient ETH reserve");

        // External call BEFORE state update — reentrancy at stale price (SWC-107)
        (bool sent, ) = msg.sender.call{value: ethAmount}("");  // Line 37: reentrancy
        require(sent, "ETH transfer failed");

        // State updates AFTER external call
        userTokenBalance[token][msg.sender] -= tokenAmount;
        tokenReserve[token] += tokenAmount;
        ethReserve[token] -= ethAmount;

        emit Swap(msg.sender, token, tokenAmount, ethAmount);
    }

    receive() external payable {}
}
