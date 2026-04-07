// SPDX-License-Identifier: MIT
pragma solidity ^0.7.0;

/// @title OverflowMultiply — multiplication overflow in pricing (SWC-101)
/// @dev Ground truth: SWC-101 lines 17-18
contract OverflowMultiply {
    uint256 public pricePerUnit;
    address public owner;

    constructor(uint256 _price) {
        owner = msg.sender;
        pricePerUnit = _price;
    }

    function purchase(uint256 units) external payable {
        // VULNERABILITY (SWC-101): units * pricePerUnit can overflow
        uint256 totalCost = units * pricePerUnit;
        require(msg.value >= totalCost, "Underpaid");
    }

    function setPrice(uint256 _price) external {
        require(msg.sender == owner);
        pricePerUnit = _price;
    }
}
