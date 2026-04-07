// SPDX-License-Identifier: MIT
// SWC-101: Integer Overflow in ERC-20 mint
pragma solidity ^0.7.0;

/**
 * @title ERC20OverflowMint
 * @notice ERC-20 token where the mint function has an unchecked
 *         totalSupply overflow (pre-0.8 Solidity, no SafeMath).
 */
contract ERC20OverflowMint {
    string public name = "OverflowMintToken";
    string public symbol = "OVM";
    uint8 public decimals = 18;
    uint256 public totalSupply;
    address public owner;

    mapping(address => uint256) public balanceOf;

    event Transfer(address indexed from, address indexed to, uint256 value);

    constructor(uint256 _initialSupply) {
        owner = msg.sender;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    // VULNERABLE: totalSupply can overflow without SafeMath (SWC-101)
    function mint(address to, uint256 amount) external onlyOwner {
        totalSupply = totalSupply + amount;   // Line 36: overflow possible
        balanceOf[to] = balanceOf[to] + amount;  // Line 37: overflow possible
        emit Transfer(address(0), to, amount);
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance");
        balanceOf[msg.sender] -= amount;
        balanceOf[to] = balanceOf[to] + amount;  // Line 44: overflow possible
        emit Transfer(msg.sender, to, amount);
        return true;
    }
}
