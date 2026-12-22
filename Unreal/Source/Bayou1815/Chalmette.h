#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Chalmette.generated.h"

UCLASS()
class AChalmette : public AActor {
    GENERATED_BODY()
public:
    AChalmette();
    virtual void BeginPlay() override;
    static double Terrain(FVector P);
    static bool Obstacle(FVector P);
    void Advance(float Dt,FVector Eye);
    void Seek(float Time);
    FString Phase() const;
    float Elapsed=0;
    bool Paused=false;
    bool Journal=false;
private:
    struct Soldier {
        int Group,Uniform;
        double X,Y,Scale,Angle;
    };
    TArray<Soldier> Roster;
    UPROPERTY() TArray<TObjectPtr<class UInstancedStaticMeshComponent>> Units;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Clouds;
    UPROPERTY() TArray<TObjectPtr<class UMaterialInstanceDynamic>> Smoke;
    UPROPERTY() TObjectPtr<class USoundWave> Report;
    UPROPERTY() TObjectPtr<class USoundWave> Volley;
    TArray<FTransform> Batches[6];
    void March();
    float LastPose=-1;
};
