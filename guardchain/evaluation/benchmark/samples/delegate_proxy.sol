// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title DelegateProxy
 * @notice Delegatecall injection (SWC-112)
 * @dev Ground truth: SWC-112 line 22
 */
contract DelegateProxy {
    address public owner;
    address public implementation;
    
    constructor(address _impl) {
        owner = msg.sender;
        implementation = _impl;
    }
    
    // VULNERABILITY (SWC-112): delegatecall to user-controllable address
    function forward(address target, bytes calldata data) external returns (bytes memory) {
        (bool success, bytes memory result) = target.delegatecall(data);
        require(success, "Delegatecall failed");
        return result;
    }
    
    function upgrade(address newImpl) external {
        require(msg.sender == owner, "Not owner");
        implementation = newImpl;
    }
    
    fallback() external payable {
        address impl = implementation;
        assembly {
            calldatacopy(0, 0, calldatasize())
            let result := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            switch result
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
    
    receive() external payable {}
}
