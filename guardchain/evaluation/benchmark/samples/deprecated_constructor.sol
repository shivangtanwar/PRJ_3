// SPDX-License-Identifier: MIT
pragma solidity ^0.6.0;

/**
 * @title DeprecatedConstructor
 * @notice Uses deprecated constructor pattern + missing visibility (SWC-118, SWC-100, SWC-108)
 * @dev Tests Solidity 0.6 compatibility. ~40 LoC.
 *      Ground truth: SWC-118 (uses constructor keyword which is fine, but state var default visibility),
 *                    SWC-100 lines 12-13 (default visibility on state vars),
 *                    SWC-108 line 24 (state variable shadowing in derived)
 */
contract Base {
    address owner;
    uint256 value;
    
    constructor() public {
        owner = msg.sender;
    }
    
    function getValue() public view returns (uint256) {
        return value;
    }
}

// VULNERABILITY (SWC-108): State variable shadowing
contract DeprecatedConstructor is Base {
    uint256 value; // shadows Base.value
    
    function setValue(uint256 _val) public {
        value = _val;
    }
    
    function withdrawAll() public {
        require(msg.sender == owner, "Not owner");
        // Intentionally using send without checking return
        msg.sender.send(address(this).balance);
    }
    
    receive() external payable {}
}
