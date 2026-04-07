// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title StakingPool
 * @notice Medium-large contract (~100 LoC) with DoS via block gas limit (SWC-128)
 * @dev Ground truth: SWC-128 line 56 (unbounded loop over stakers array)
 */
contract StakingPool {
    struct Stake {
        uint256 amount;
        uint256 timestamp;
        uint256 rewardDebt;
    }
    
    address public owner;
    uint256 public rewardRate;   // rewards per second per token
    uint256 public totalStaked;
    uint256 public lastRewardTime;
    uint256 public accRewardPerToken;
    
    address[] public stakers;   // Grows unbounded — DoS risk
    mapping(address => Stake) public stakes;
    mapping(address => bool) public hasStaked;
    
    event Staked(address indexed user, uint256 amount);
    event Unstaked(address indexed user, uint256 amount);
    event RewardsClaimed(address indexed user, uint256 amount);
    
    constructor(uint256 _rewardRate) {
        owner = msg.sender;
        rewardRate = _rewardRate;
        lastRewardTime = block.timestamp;
    }
    
    function stake() external payable {
        require(msg.value > 0, "Must stake something");
        
        _updateRewards();
        
        if (!hasStaked[msg.sender]) {
            stakers.push(msg.sender);
            hasStaked[msg.sender] = true;
        }
        
        stakes[msg.sender].amount += msg.value;
        stakes[msg.sender].timestamp = block.timestamp;
        totalStaked += msg.value;
        
        emit Staked(msg.sender, msg.value);
    }
    
    // VULNERABILITY (SWC-128): Unbounded loop — DoS via block gas limit
    function distributeRewards() external {
        require(msg.sender == owner, "Not owner");
        _updateRewards();
        
        for (uint256 i = 0; i < stakers.length; i++) {
            address staker = stakers[i];
            uint256 pending = _pendingRewards(staker);
            if (pending > 0) {
                stakes[staker].rewardDebt += pending;
                (bool success, ) = staker.call{value: pending}("");
                require(success, "Transfer failed");
                emit RewardsClaimed(staker, pending);
            }
        }
    }
    
    function unstake(uint256 amount) external {
        require(stakes[msg.sender].amount >= amount, "Insufficient stake");
        
        _updateRewards();
        
        uint256 pending = _pendingRewards(msg.sender);
        stakes[msg.sender].amount -= amount;
        totalStaked -= amount;
        
        uint256 total = amount + pending;
        (bool success, ) = msg.sender.call{value: total}("");
        require(success, "Transfer failed");
        
        emit Unstaked(msg.sender, amount);
        if (pending > 0) emit RewardsClaimed(msg.sender, pending);
    }
    
    function _updateRewards() internal {
        if (totalStaked > 0) {
            uint256 elapsed = block.timestamp - lastRewardTime;
            accRewardPerToken += (elapsed * rewardRate * 1e18) / totalStaked;
        }
        lastRewardTime = block.timestamp;
    }
    
    function _pendingRewards(address user) internal view returns (uint256) {
        return (stakes[user].amount * accRewardPerToken / 1e18) - stakes[user].rewardDebt;
    }
    
    function getStakerCount() external view returns (uint256) {
        return stakers.length;
    }
    
    receive() external payable {}
}
