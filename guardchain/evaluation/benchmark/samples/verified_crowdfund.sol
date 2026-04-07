// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title VerifiedCrowdfund — typical verified crowdfund (negative control, Tier 2)
/// @notice No known vulnerabilities.
contract VerifiedCrowdfund {
    address public creator;
    uint256 public goal;
    uint256 public deadline;
    mapping(address => uint256) public pledges;
    uint256 public totalPledged;
    bool public claimed;

    constructor(uint256 _goal, uint256 _duration) {
        creator = msg.sender;
        goal = _goal;
        deadline = block.timestamp + _duration;
    }

    function pledge() external payable {
        require(block.timestamp < deadline, "Ended");
        pledges[msg.sender] += msg.value;
        totalPledged += msg.value;
    }

    function claim() external {
        require(msg.sender == creator, "Not creator");
        require(block.timestamp >= deadline, "Not ended");
        require(totalPledged >= goal, "Goal not met");
        require(!claimed, "Already claimed");
        claimed = true;
        (bool ok, ) = creator.call{value: totalPledged}("");
        require(ok, "Failed");
    }

    function refund() external {
        require(block.timestamp >= deadline, "Not ended");
        require(totalPledged < goal, "Goal met");
        uint256 amt = pledges[msg.sender];
        require(amt > 0, "Nothing");
        pledges[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: amt}("");
        require(ok, "Failed");
    }
}
