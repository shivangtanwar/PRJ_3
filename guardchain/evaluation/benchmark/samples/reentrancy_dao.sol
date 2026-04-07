// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title ReentrancyDAO — cross-function reentrancy (SWC-107)
/// @dev Ground truth: SWC-107 lines 22-30
contract ReentrancyDAO {
    mapping(address => uint256) public shares;
    uint256 public totalShares;

    function buyShares() external payable {
        require(msg.value > 0, "Send ETH");
        shares[msg.sender] += msg.value;
        totalShares += msg.value;
    }

    // VULNERABILITY (SWC-107): External call before state update
    function sellShares(uint256 amount) external {
        require(shares[msg.sender] >= amount, "Insufficient");
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "Transfer failed");
        shares[msg.sender] -= amount;
        totalShares -= amount;
    }

    receive() external payable {}
}
