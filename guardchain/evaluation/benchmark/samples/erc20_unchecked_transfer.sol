// SPDX-License-Identifier: MIT
// SWC-104: Unchecked external call in ERC-20 fee distribution
pragma solidity ^0.8.0;

/**
 * @title ERC20UncheckedTransfer
 * @notice ERC-20 token with a fee-on-transfer mechanism that sends
 *         fees to a treasury address using a low-level call whose
 *         return value is not checked.
 */
contract ERC20UncheckedTransfer {
    string public name = "FeeToken";
    string public symbol = "FEE";
    uint8 public decimals = 18;
    uint256 public totalSupply;
    address public treasury;
    uint256 public feePercent = 1; // 1% fee

    mapping(address => uint256) public balanceOf;

    event Transfer(address indexed from, address indexed to, uint256 value);

    constructor(uint256 _initialSupply, address _treasury) {
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
        treasury = _treasury;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance");

        uint256 fee = (amount * feePercent) / 100;
        uint256 netAmount = amount - fee;

        balanceOf[msg.sender] -= amount;
        balanceOf[to] += netAmount;
        balanceOf[treasury] += fee;

        // VULNERABLE: Send fee ETH to treasury without checking return (SWC-104)
        if (fee > 0) {
            treasury.call{value: 0}(  // Line 42: unchecked return value
                abi.encodeWithSignature("receiveFee(uint256)", fee)
            );
        }

        emit Transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        require(balanceOf[from] >= amount, "Insufficient balance");
        uint256 fee = (amount * feePercent) / 100;
        uint256 netAmount = amount - fee;

        balanceOf[from] -= amount;
        balanceOf[to] += netAmount;

        // VULNERABLE: Same unchecked call pattern (SWC-104)
        treasury.call{value: 0}(  // Line 61: unchecked return value
            abi.encodeWithSignature("receiveFee(uint256)", fee)
        );

        emit Transfer(from, to, amount);
        return true;
    }
}
