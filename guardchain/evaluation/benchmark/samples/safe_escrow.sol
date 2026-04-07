// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title SafeEscrow — proper escrow with checks-effects-interactions (negative control, Tier 1)
contract SafeEscrow {
    address public immutable buyer;
    address public immutable seller;
    address public immutable arbiter;
    uint256 public amount;
    bool public released;
    bool public refunded;

    constructor(address _seller, address _arbiter) payable {
        buyer = msg.sender;
        seller = _seller;
        arbiter = _arbiter;
        amount = msg.value;
    }

    function release() external {
        require(msg.sender == buyer || msg.sender == arbiter, "Unauthorized");
        require(!released && !refunded, "Already resolved");
        released = true;
        (bool ok, ) = seller.call{value: amount}("");
        require(ok, "Transfer failed");
    }

    function refund() external {
        require(msg.sender == seller || msg.sender == arbiter, "Unauthorized");
        require(!released && !refunded, "Already resolved");
        refunded = true;
        (bool ok, ) = buyer.call{value: amount}("");
        require(ok, "Transfer failed");
    }
}
