// SPDX-License-Identifier: MIT
// SWC-107 + SWC-104: Payment channel with replay and unchecked transfer
pragma solidity ^0.8.0;

/**
 * @title PaymentChannel
 * @notice A simple payment channel that is vulnerable to:
 *         1. Unchecked low-level call when closing (SWC-104)
 *         2. Reentrancy in the close function (SWC-107)
 *         The close function sends ETH before updating state.
 */
contract PaymentChannel {
    address public sender;
    address public recipient;
    uint256 public expiration;
    mapping(bytes32 => bool) public usedSignatures;

    constructor(address _recipient, uint256 _duration) payable {
        sender = msg.sender;
        recipient = _recipient;
        expiration = block.timestamp + _duration;
    }

    // VULNERABLE: External call before state update (SWC-107)
    // and unchecked return value from call (SWC-104)
    function close(uint256 amount, bytes memory signature) external {
        require(msg.sender == recipient, "Not recipient");
        require(amount <= address(this).balance, "Insufficient funds");

        bytes32 sigHash = keccak256(signature);

        // Send payment before marking signature used — reentrancy (SWC-107)
        (bool sent, ) = recipient.call{value: amount}("");  // Line 33: reentrancy + unchecked

        usedSignatures[sigHash] = true;  // State update AFTER external call
    }

    // VULNERABLE: Unchecked return value on refund (SWC-104)
    function claimTimeout() external {
        require(block.timestamp >= expiration, "Channel not expired");
        sender.call{value: address(this).balance}("");  // Line 41: unchecked return
    }

    receive() external payable {}
}
