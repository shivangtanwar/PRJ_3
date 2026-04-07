// SPDX-License-Identifier: MIT
pragma solidity ^0.7.0;

/**
 * @title TokenSale
 * @notice Integer overflow in token sale + unchecked return (SWC-101, SWC-104)
 * @dev ~70 LoC. Uses Solidity 0.7 (no automatic overflow checks).
 *      Ground truth: SWC-101 lines 34,39; SWC-104 line 54
 */
contract TokenSale {
    address public owner;
    mapping(address => uint256) public balances;
    uint256 public tokenPrice;
    uint256 public totalSupply;
    uint256 public maxSupply;
    
    event TokensPurchased(address buyer, uint256 amount);
    event TokensTransferred(address from, address to, uint256 amount);
    
    constructor(uint256 _price, uint256 _maxSupply) {
        owner = msg.sender;
        tokenPrice = _price;
        maxSupply = _maxSupply;
    }
    
    function buy(uint256 numTokens) external payable {
        require(msg.value > 0, "Must send ETH");
        
        // VULNERABILITY (SWC-101): Integer overflow — numTokens * tokenPrice can overflow
        uint256 cost = numTokens * tokenPrice;
        require(msg.value >= cost, "Insufficient payment");
        
        // VULNERABILITY (SWC-101): totalSupply overflow
        totalSupply += numTokens;
        balances[msg.sender] += numTokens;
        
        emit TokensPurchased(msg.sender, numTokens);
    }
    
    function transfer(address to, uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        balances[to] += amount;
        emit TokensTransferred(msg.sender, to, amount);
    }
    
    function withdraw() external {
        require(msg.sender == owner, "Not owner");
        // VULNERABILITY (SWC-104): Unchecked call return value
        msg.sender.call{value: address(this).balance}("");
    }
    
    function balanceOf(address account) external view returns (uint256) {
        return balances[account];
    }
    
    function contractBalance() external view returns (uint256) {
        return address(this).balance;
    }
}
