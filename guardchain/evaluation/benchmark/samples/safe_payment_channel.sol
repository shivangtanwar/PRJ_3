// SPDX-License-Identifier: MIT
// Negative control: Secure payment channel with no vulnerabilities
pragma solidity ^0.8.0;

/**
 * @title SafePaymentChannel
 * @notice Correctly implemented payment channel with:
 *         - Nonce-based replay protection
 *         - Checks-effects-interactions pattern
 *         - Proper reentrancy guard
 *         - Checked return values
 *         No known vulnerabilities.
 */
contract SafePaymentChannel {
    address public sender;
    address public recipient;
    uint256 public expiration;
    bool private locked;

    mapping(uint256 => bool) public usedNonces;

    event ChannelClosed(uint256 amount, uint256 nonce);

    modifier noReentrant() {
        require(!locked, "No reentrancy");
        locked = true;
        _;
        locked = false;
    }

    constructor(address _recipient, uint256 _duration) payable {
        sender = msg.sender;
        recipient = _recipient;
        expiration = block.timestamp + _duration;
    }

    function close(uint256 amount, uint256 nonce, bytes memory signature) external noReentrant {
        require(msg.sender == recipient, "Not recipient");
        require(!usedNonces[nonce], "Nonce already used");
        require(amount <= address(this).balance, "Insufficient funds");

        // Checks
        bytes32 message = keccak256(abi.encodePacked(address(this), amount, nonce));
        require(_verify(message, signature), "Invalid signature");

        // Effects first (before interactions)
        usedNonces[nonce] = true;

        // Interactions last — with return value check
        (bool sent, ) = payable(recipient).call{value: amount}("");
        require(sent, "Transfer failed");

        emit ChannelClosed(amount, nonce);
    }

    function claimTimeout() external noReentrant {
        require(block.timestamp >= expiration, "Channel not expired");
        require(msg.sender == sender, "Not sender");

        uint256 balance = address(this).balance;

        (bool sent, ) = payable(sender).call{value: balance}("");
        require(sent, "Transfer failed");
    }

    function _verify(bytes32 message, bytes memory sig) internal view returns (bool) {
        bytes32 ethSignedMessage = keccak256(
            abi.encodePacked("\x19Ethereum Signed Message:\n32", message)
        );
        (bytes32 r, bytes32 s, uint8 v) = _splitSignature(sig);
        return ecrecover(ethSignedMessage, v, r, s) == sender;
    }

    function _splitSignature(bytes memory sig) internal pure returns (bytes32 r, bytes32 s, uint8 v) {
        require(sig.length == 65, "Invalid signature length");
        assembly {
            r := mload(add(sig, 32))
            s := mload(add(sig, 64))
            v := byte(0, mload(add(sig, 96)))
        }
    }

    receive() external payable {}
}
