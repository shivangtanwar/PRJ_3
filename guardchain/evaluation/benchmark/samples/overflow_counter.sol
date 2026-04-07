// SPDX-License-Identifier: MIT
pragma solidity ^0.7.0;

/// @title OverflowCounter — multiple overflow sites (SWC-101)
/// @dev Ground truth: SWC-101 lines 14-16, SWC-101 lines 20-22
contract OverflowCounter {
    uint256 public counter;
    mapping(address => uint256) public contributions;

    function increment(uint256 amount) external {
        // VULNERABILITY (SWC-101): overflow in counter += amount
        counter += amount;
    }

    function contribute() external payable {
        // VULNERABILITY (SWC-101): overflow in contributions accumulation
        contributions[msg.sender] += msg.value;
        counter += 1;
    }

    function getTotal() external view returns (uint256) {
        return counter;
    }
}
