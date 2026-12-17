(animgraph `AnimGraph`
  (bind StateMachine_1 (`StateMachine` :`Machine` `Main States`))
  (bind Slot_0 (`Slot` :`Source` StateMachine_1))
  (bind ControlRig_1 (`ControlRig` :`Source` Slot_0 :`Alpha` (`KismetMathLibrary.SelectFloat` 0.0 1.0 (`self.IsSlotActive` "DefaultSlot")) :`ShouldDoIKTrace` (not (`self.Is Falling`)) :`ControlRigAssetReference` (struct :`BlueprintRigClass` /Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK.CR_Mannequin_FootIK_C) :`bSetRefPoseFromSkeleton` true :`AlphaBoolBlend` (struct :`BlendOption` Linear)))
  (bind Root_0 (`Root` :`Result` ControlRig_1))
  (bind StateMachine_0 (`StateMachine` :`Machine` `Locomotion`))
  (bind SaveCachedPose_0 (`SaveCachedPose` :`CacheName` "Locomotion" :`Pose` StateMachine_0)))

(statemachine `Locomotion`
  (entry `Idle`)
  (state `Idle`
    (bind SequencePlayer_2 (`SequencePlayer` :`Sequence` /Game/NeonRequiem/Characters/MetaHumans/Animations/Player/MH_MM_Idle.MH_MM_Idle))
    (bind StateResult_0 (`StateResult` :`Result` SequencePlayer_2)))
  (state `Walk / Run`
    (bind BlendSpacePlayer_0 (`BlendSpacePlayer` :`X` (`self.Direction`) :`Y` (`self.Ground Speed`) :`BlendSpace` /Game/NeonRequiem/Characters/MetaHumans/Animations/Player/MH_BS_Idle_Walk_Run.MH_BS_Idle_Walk_Run))
    (bind StateResult_0 (`StateResult` :`Result` BlendSpacePlayer_0)))
  (transition `Idle` `Walk / Run` (rule (`self.Should Move`)))
  (transition `Walk / Run` `Idle` :`CrossfadeDuration` 0.3 :`BlendMode` Cubic (rule (not (`self.Should Move`)))))

(statemachine `Main States`
  (entry `Locomotion`)
  (state `Fall Loop` :`bAlwaysResetOnEntry` true
    (bind SequencePlayer_3 (`SequencePlayer` :`Sequence` /Game/NeonRequiem/Characters/MetaHumans/Animations/Player/MH_MM_Fall_Loop.MH_MM_Fall_Loop))
    (bind StateResult_0 (`StateResult` :`Result` SequencePlayer_3)))
  (state `Jump` :`bAlwaysResetOnEntry` true
    (bind SequencePlayer_0 (`SequencePlayer` :`Sequence` /Game/NeonRequiem/Characters/MetaHumans/Animations/Player/MH_MM_Jump.MH_MM_Jump :`bLoopAnimation` false))
    (bind StateResult_0 (`StateResult` :`Result` SequencePlayer_0)))
  (state `Land` :`bAlwaysResetOnEntry` true
    (bind SequencePlayer_4 (`SequencePlayer` :`Sequence` /Game/NeonRequiem/Characters/MetaHumans/Animations/Player/MH_MM_Land.MH_MM_Land :`bLoopAnimation` false))
    (bind StateResult_0 (`StateResult` :`Result` SequencePlayer_4)))
  (state `Locomotion`
    (bind UseCachedPose_0 (`UseCachedPose` :`Cache` "Locomotion"))
    (bind StateResult_0 (`StateResult` :`Result` UseCachedPose_0)))
  (alias `To Falling` (of `Land` `Locomotion`))
  (alias `To Land` (of `Fall Loop` `Jump`))
  (transition `Jump` `Fall Loop` :`CrossfadeDuration` 0.3 :`BlendMode` Cubic :`bAutomaticRuleBasedOnSequencePlayerInState` true (rule false))
  (transition `Land` `Locomotion` :`CrossfadeDuration` 0.4 :`BlendMode` Cubic :`bAutomaticRuleBasedOnSequencePlayerInState` true (rule false))
  (transition `Land` `Locomotion` :`CrossfadeDuration` 0.5 :`BlendMode` Cubic (rule (`self.Should Move`)))
  (transition `To Falling` `Fall Loop` :`PriorityOrder` 2 :`CrossfadeDuration` 0.4 :`BlendMode` Cubic (rule (`self.Is Falling`)))
  (transition `To Falling` `Jump` :`CrossfadeDuration` 0.15 :`BlendMode` Cubic (rule (bind (_velocity_x _velocity_y _velocity_z) (`KismetMathLibrary.BreakVector` (`self.Velocity`))) (and (`self.Is Falling`) (> _velocity_z 100.0))))
  (transition `To Land` `Land` :`CrossfadeDuration` 0.1 :`BlendMode` Cubic (rule (not (`self.Is Falling`)))))
