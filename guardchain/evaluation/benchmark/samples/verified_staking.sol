// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title VerifiedStaking — typical Etherscan-verified staking (negative control, Tier 2)
/// @notice No known vulnerabilities. Standard stake-withdraw pattern.
contract VerifiedStaking {
    mapping(address => uint256) public staked;
    mapping(address => uint256) public stakingTime;
    uint256 public totalStaked;

    function stake() external payable {
        require(msg.value > 0);
        staked[msg.sender] += msg.value;
        stakingTime[msg.sender] = block.timestamp;
        totalStaked += msg.value;
    }

    function unstake(uint256 amount) external {
        require(staked[msg.sender] >= amount);
        staked[msg.sender] -= amount;
        totalStaked -= amount;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "Failed");
    }

    function getStaked(address user) external view returns (uint256) {
        return staked[user];
    }
}
