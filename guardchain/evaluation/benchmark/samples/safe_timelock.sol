// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title SafeTimeLock — proper timelock (negative control, Tier 1)
contract SafeTimeLock {
    address public immutable beneficiary;
    uint256 public immutable releaseTime;

    constructor(address _beneficiary, uint256 _delay) payable {
        beneficiary = _beneficiary;
        releaseTime = block.timestamp + _delay;
    }

    function release() external {
        require(block.timestamp >= releaseTime, "Too early");
        require(msg.sender == beneficiary, "Not beneficiary");
        uint256 bal = address(this).balance;
        require(bal > 0, "Empty");
        (bool ok, ) = beneficiary.call{value: bal}("");
        require(ok, "Transfer failed");
    }

    receive() external payable {}
}
