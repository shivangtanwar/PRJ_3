// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title TimelockVault
 * @notice Timestamp dependence + weak randomness (SWC-116, SWC-120)
 * @dev Ground truth: SWC-116 line 32, SWC-120 line 43
 */
contract TimelockVault {
    struct Lock {
        uint256 amount;
        uint256 unlockTime;
        bool claimed;
    }
    
    mapping(address => Lock) public locks;
    uint256 public totalLocked;
    
    event Locked(address indexed user, uint256 amount, uint256 unlockTime);
    event Claimed(address indexed user, uint256 amount);
    event LotteryWon(address indexed winner, uint256 prize);
    
    function lockFunds(uint256 duration) external payable {
        require(msg.value > 0, "Must send ETH");
        require(locks[msg.sender].amount == 0, "Already locked");
        
        locks[msg.sender] = Lock({
            amount: msg.value,
            // VULNERABILITY (SWC-116): Timestamp used for critical logic
            unlockTime: block.timestamp + duration,
            claimed: false
        });
        totalLocked += msg.value;
        emit Locked(msg.sender, msg.value, block.timestamp + duration);
    }
    
    function claimFunds() external {
        Lock storage lock = locks[msg.sender];
        require(lock.amount > 0, "No locked funds");
        // VULNERABILITY (SWC-116): Miner can manipulate block.timestamp
        require(block.timestamp >= lock.unlockTime, "Still locked");
        require(!lock.claimed, "Already claimed");
        
        lock.claimed = true;
        totalLocked -= lock.amount;
        
        (bool success, ) = msg.sender.call{value: lock.amount}("");
        require(success, "Transfer failed");
        emit Claimed(msg.sender, lock.amount);
    }
    
    // VULNERABILITY (SWC-120): Weak randomness using block variables
    function lottery() external {
        require(locks[msg.sender].amount > 0, "Must have locked funds");
        uint256 random = uint256(keccak256(abi.encodePacked(
            block.timestamp,
            block.difficulty,
            msg.sender
        )));
        
        if (random % 100 < 5) {
            uint256 prize = address(this).balance / 10;
            (bool success, ) = msg.sender.call{value: prize}("");
            require(success, "Transfer failed");
            emit LotteryWon(msg.sender, prize);
        }
    }
    
    function getTimeRemaining(address user) external view returns (uint256) {
        if (block.timestamp >= locks[user].unlockTime) return 0;
        return locks[user].unlockTime - block.timestamp;
    }
}
